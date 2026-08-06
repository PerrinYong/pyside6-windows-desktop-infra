import asyncio
import sys
from pathlib import Path

from process_orchestration import AsyncProcessRunner, OutputEvent, OutputStream, TargetJob


def test_captures_structured_process_output() -> None:
    async def scenario() -> None:
        events: list[OutputEvent] = []
        job = TargetJob(
            target_id="sample",
            executable=Path(sys.executable),
            arguments=(
                "-c",
                "import sys; print('standard output'); print('standard error', file=sys.stderr)",
            ),
        )

        result = await AsyncProcessRunner().run(job, events.append)

        assert result.succeeded
        assert {(event.stream, event.line) for event in events} == {
            (OutputStream.STDOUT, "standard output"),
            (OutputStream.STDERR, "standard error"),
        }

    asyncio.run(scenario())
