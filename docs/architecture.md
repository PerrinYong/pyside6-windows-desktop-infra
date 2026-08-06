# Application architecture

The architecture separates editable UI assets, generated bindings, feature adapters, runtime services, and the composition root. Generated code knows Qt widgets but not application services; services know neither widgets nor generated classes.

```mermaid
flowchart TD
    Forms["Designer .ui forms"] --> Generated["Generated UI modules"]
    Resources["QSS + images + .qrc"] --> Generated
    Generated --> Features["Feature adapters"]
    Entry["Composition root"] --> Shell["Generated application shell"]
    Entry --> Registry["Feature registry"]
    Entry --> Services["Long-lived services"]
    Registry --> Features
    Features --> State["Guarded state machine"]
    Features --> Bridge["Qt signal bridge"]
    Services --> Async["Dedicated asyncio loop"]
    State --> Hooks["Transactional hooks"]
    Async --> Jobs["Async and subprocess work"]
    Hooks --> Jobs
    Jobs --> Bridge
```

## UI source and generated boundary

Files under `ui`, `assets`, and `resources` are source assets. `scripts/generate-qt.ps1` converts them into modules under `desktop_infra/generated`. Those modules are committed for transparent review and source distribution, but application code never modifies them manually. CI regenerates them before analysis and tests.

Generated classes only create widgets and resources. Behavior lives in `feature_modules`, which makes a Designer form reusable without hiding application ownership inside generated code.

## Composition root and features

`app.py` is the only layer that knows all concrete service and feature types. It constructs long-lived services, creates the window, registers features, mounts them, and wires reverse-order shutdown.

`FeatureRegistry` intentionally provides a small contract:

- stable and unique `feature_id` values;
- deterministic mounting order;
- no registration after mounting; and
- idempotent reverse-order shutdown.

It is composition plumbing, not a plugin discovery framework. Explicit registration keeps dependencies and startup order visible in code review.

## Lifecycle state

The state machine declares valid transitions and serializes them. Side effects belong to lifecycle hooks. If an ordered startup hook fails, completed hooks compensate in reverse order before the transition error reaches the UI.

## GUI thread boundary

Widgets initiate work but do not run blocking operations. A dedicated asyncio service owns non-GUI tasks. Workers publish immutable results or progress through `QtSignalBridge`; queued Qt connections marshal them to the GUI thread.

This is an explicit alternative to qasync. It suits applications where isolating subprocess and I/O orchestration is more important than writing GUI callbacks as coroutines.

## Source and packaged paths

Compiled Qt resources contain read-only assets required by the program. `ApplicationPaths` separately resolves writable per-user configuration, data, and logs. No code assumes the current working directory or a developer-machine path is the installation directory.

## Extension rule

A new visual feature normally adds one `.ui` form, one generated binding entry, one adapter implementing `FeatureModule`, and one explicit registration call. Core logic should remain plain Python or live behind an infrastructure service so it can be tested without a window.
