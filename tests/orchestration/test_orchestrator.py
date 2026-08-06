import asyncio
from pathlib import Path

import pytest
from process_orchestration import JobFailed, MultiTargetOrchestrator, TargetJob, TargetResult


class FakeRunner:
    def __init__(self, failures: set[str] | None = None) -> None:
        self.failures = failures or set()
        self.active = 0
        self.max_active = 0

    async def run(self, job, emit=None):
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        try:
            await asyncio.sleep(0.01)
            return TargetResult(job.target_id, 1 if job.target_id in self.failures else 0, 0.01)
        finally:
            self.active -= 1


def jobs(count: int):
    return [TargetJob(str(index), Path("worker")) for index in range(count)]


def test_parallelism_is_bounded() -> None:
    async def scenario() -> None:
        runner = FakeRunner()
        orchestrator = MultiTargetOrchestrator(max_parallel=2, runner=runner)
        results = await orchestrator.run(jobs(5))
        assert len(results) == 5
        assert runner.max_active == 2

    asyncio.run(scenario())


def test_fail_fast_reports_completed_failure() -> None:
    async def scenario() -> None:
        runner = FakeRunner({"0"})
        orchestrator = MultiTargetOrchestrator(max_parallel=1, fail_fast=True, runner=runner)
        with pytest.raises(JobFailed) as error:
            await orchestrator.run(jobs(4))
        assert error.value.failed_target == "0"
        assert set(error.value.completed) == {"0"}

    asyncio.run(scenario())
