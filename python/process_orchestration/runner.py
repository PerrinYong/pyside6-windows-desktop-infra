from __future__ import annotations

import asyncio
import inspect
import os
import time
from collections.abc import Awaitable, Callable

from .model import OutputEvent, OutputStream, TargetJob, TargetResult

EventSink = Callable[[OutputEvent], Awaitable[None] | None]


class AsyncProcessRunner:
    def __init__(self, *, terminate_grace_seconds: float = 3.0) -> None:
        self.terminate_grace_seconds = terminate_grace_seconds

    async def run(self, job: TargetJob, emit: EventSink | None = None) -> TargetResult:
        if not job.target_id:
            raise ValueError("target_id is required")
        started = time.monotonic()
        environment = os.environ.copy()
        environment.update(job.environment)
        process = await asyncio.create_subprocess_exec(
            str(job.executable),
            *job.arguments,
            cwd=job.working_directory,
            env=environment,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        assert process.stdout is not None
        assert process.stderr is not None
        pumps = [
            asyncio.create_task(
                self._pump(job.target_id, OutputStream.STDOUT, process.stdout, emit)
            ),
            asyncio.create_task(
                self._pump(job.target_id, OutputStream.STDERR, process.stderr, emit)
            ),
        ]
        try:
            if job.timeout_seconds is None:
                return_code = await process.wait()
            else:
                return_code = await asyncio.wait_for(process.wait(), timeout=job.timeout_seconds)
        except (asyncio.CancelledError, TimeoutError):
            await self._terminate(process)
            raise
        finally:
            await asyncio.gather(*pumps, return_exceptions=True)

        return TargetResult(job.target_id, return_code, time.monotonic() - started)

    async def _pump(
        self,
        target_id: str,
        stream_name: OutputStream,
        stream: asyncio.StreamReader,
        emit: EventSink | None,
    ) -> None:
        while line := await stream.readline():
            if emit is None:
                continue
            result = emit(
                OutputEvent(target_id, stream_name, line.decode("utf-8", errors="replace").rstrip())
            )
            if inspect.isawaitable(result):
                await result

    async def _terminate(self, process: asyncio.subprocess.Process) -> None:
        if process.returncode is not None:
            return
        process.terminate()
        try:
            await asyncio.wait_for(process.wait(), timeout=self.terminate_grace_seconds)
        except TimeoutError:
            process.kill()
            await process.wait()
