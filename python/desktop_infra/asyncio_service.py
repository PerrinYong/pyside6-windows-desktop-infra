from __future__ import annotations

import asyncio
from collections.abc import Coroutine
from concurrent.futures import Future
from threading import Event, Lock, Thread
from typing import Any


class AsyncioService:
    """Owns an asyncio loop on a worker thread for non-GUI operations."""

    def __init__(self, *, startup_timeout: float = 5.0) -> None:
        self._ready = Event()
        self._lock = Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._closed = False
        self._thread = Thread(target=self._run_loop, name="asyncio-worker", daemon=True)
        self._thread.start()
        if not self._ready.wait(startup_timeout) or self._loop is None:
            raise RuntimeError("asyncio worker loop did not start")

    def submit[T](self, coroutine: Coroutine[Any, Any, T]) -> Future[T]:
        with self._lock:
            if self._closed or self._loop is None:
                coroutine.close()
                raise RuntimeError("asyncio service is closed")
            return asyncio.run_coroutine_threadsafe(coroutine, self._loop)

    def close(self, timeout: float = 5.0) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
            loop = self._loop

        if loop is not None:
            loop.call_soon_threadsafe(loop.stop)
        self._thread.join(timeout)
        if self._thread.is_alive():
            raise TimeoutError("asyncio worker loop did not stop")

    def _run_loop(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop
        self._ready.set()
        try:
            loop.run_forever()
        finally:
            pending = asyncio.all_tasks(loop)
            for task in pending:
                task.cancel()
            if pending:
                loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
            loop.run_until_complete(loop.shutdown_asyncgens())
            loop.close()
