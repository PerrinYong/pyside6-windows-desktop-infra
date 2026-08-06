from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Iterable
from dataclasses import replace
from pathlib import Path
from typing import Protocol

from .model import OutputEvent, TargetJob, TargetResult
from .runner import AsyncProcessRunner, EventSink


class JobRunner(Protocol):
    async def run(self, job: TargetJob, emit: EventSink | None = None) -> TargetResult: ...


class ArtifactCollector(Protocol):
    async def collect(self, job: TargetJob, result: TargetResult) -> Iterable[Path]: ...


class JobFailed(RuntimeError):
    def __init__(self, failed_target: str, completed: dict[str, TargetResult]) -> None:
        super().__init__(f"target failed: {failed_target}")
        self.failed_target = failed_target
        self.completed = completed


class MultiTargetOrchestrator:
    def __init__(
        self,
        *,
        max_parallel: int = 4,
        fail_fast: bool = False,
        runner: JobRunner | None = None,
        collector: ArtifactCollector | None = None,
    ) -> None:
        if max_parallel < 1:
            raise ValueError("max_parallel must be positive")
        self.max_parallel = max_parallel
        self.fail_fast = fail_fast
        self.runner = runner or AsyncProcessRunner()
        self.collector = collector

    async def run(
        self,
        jobs: Iterable[TargetJob],
        emit: Callable[[OutputEvent], Awaitable[None] | None] | None = None,
    ) -> dict[str, TargetResult]:
        job_list = list(jobs)
        target_ids = [job.target_id for job in job_list]
        if len(target_ids) != len(set(target_ids)):
            raise ValueError("target IDs must be unique")

        semaphore = asyncio.Semaphore(self.max_parallel)

        async def run_one(job: TargetJob) -> TargetResult:
            async with semaphore:
                result = await self.runner.run(job, emit)
                if self.collector is not None:
                    artifacts = tuple(await self.collector.collect(job, result))
                    result = replace(result, artifacts=artifacts)
                return result

        tasks = {
            asyncio.create_task(run_one(job), name=f"target:{job.target_id}"): job
            for job in job_list
        }
        completed: dict[str, TargetResult] = {}
        try:
            pending = set(tasks)
            while pending:
                done, pending = await asyncio.wait(
                    pending,
                    return_when=(
                        asyncio.FIRST_COMPLETED if self.fail_fast else asyncio.ALL_COMPLETED
                    ),
                )
                for task in done:
                    job = tasks[task]
                    result = await task
                    completed[job.target_id] = result
                    if self.fail_fast and not result.succeeded:
                        for remaining in pending:
                            remaining.cancel()
                        await asyncio.gather(*pending, return_exceptions=True)
                        raise JobFailed(job.target_id, completed)
            return completed
        except Exception:
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            raise
