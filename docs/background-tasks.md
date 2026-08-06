# Long-running and parallel background tasks

`AsyncioService` owns an event loop on a worker thread. Qt widgets submit asynchronous work without running an event loop or blocking operation on the GUI thread. Application shutdown stops the loop, cancels pending work, and joins the worker thread.

For external tools, one worker process per target provides isolation: a crash, target-specific dependency, or output stream on one target does not corrupt another target's in-process state.

`MultiTargetOrchestrator` adds the policies needed around those workers:

- a semaphore limits concurrent jobs;
- target IDs are unique and stable;
- stdout/stderr become structured `(target, stream, line)` events;
- each job may define a timeout;
- cancellation terminates, waits, then kills after a grace period;
- fail-fast mode cancels jobs that have not completed;
- artifact generation is an injected post-run protocol.

The GUI consumes output events and job snapshots through Qt signals. It does not hold raw subprocess objects or manage event loops.
