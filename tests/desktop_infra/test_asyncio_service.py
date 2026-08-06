import asyncio

import pytest
from desktop_infra.asyncio_service import AsyncioService


def test_runs_coroutine_on_worker_loop() -> None:
    async def calculate() -> int:
        await asyncio.sleep(0)
        return 42

    service = AsyncioService()
    try:
        assert service.submit(calculate()).result(timeout=1) == 42
    finally:
        service.close()


def test_rejects_work_after_close() -> None:
    async def calculate() -> int:
        return 42

    service = AsyncioService()
    service.close()

    with pytest.raises(RuntimeError, match="closed"):
        service.submit(calculate())
