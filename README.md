# PySide6 Windows Desktop Infra

English | [简体中文](README.zh-CN.md)

A Windows-first engineering baseline that carries a PySide6 application from **visual UI editing**, through **feature composition and reliable background work**, to a **verified, package-ready desktop artifact**.

This repository is for process-owning engineering tools rather than content-oriented desktop apps: launchers, device tools, local service consoles, data utilities, test workbenches, and other applications that coordinate long-running or external work.

Current baseline: [PySide6 6.11.1](https://pypi.org/project/PySide6/) on Python 3.12–3.14, Qt Widgets/Designer, `pytest-qt`, `pyside6-deploy`, and Windows GitHub Actions.

## The problem it solves

PySide6 provides excellent UI bindings and deployment tools, but a production desktop team still has to define how the pieces cooperate:

- designers and developers need a repeatable `.ui` editing and code-generation contract;
- features must join a common shell without turning the entry point into a global manager;
- resources must behave the same from source and from a frozen executable;
- background jobs and subprocesses must not freeze or outlive the GUI;
- startup, failure compensation, shutdown, and local settings need explicit ownership;
- CI must test the inputs that are actually packaged; and
- a Windows release needs smoke tests, optional signing, checksums, provenance, and a predictable archive.

This project supplies that missing engineering contract as a small executable reference implementation.

## The differentiator: one continuous desktop workflow

```mermaid
flowchart LR
    Designer["Qt Designer<br/>.ui forms"] --> Generate["pyside6-uic / pyside6-rcc"]
    Assets["QSS, icons, resources.qrc"] --> Generate
    Generate --> Modules["Generated Python modules"]
    Modules --> Compose["Shell + feature registry<br/>composition root"]
    Compose --> Runtime["Lifecycle, async work,<br/>subprocess ownership"]
    Runtime --> Verify["Lint, types, unit + UI tests"]
    Verify --> Deploy["pyside6-deploy"]
    Deploy --> Smoke["Frozen-app smoke test"]
    Smoke --> Release["Sign, manifest, SHA-256,<br/>ZIP, attestation, release"]
```

The main value is not any one box. It is the checked-in convention between them:

- `.ui`, `.qrc`, QSS, and images are the editable source assets;
- generated Python is deterministic build input and is never hand-edited;
- each feature owns a Designer view plus a thin adapter and declares a stable identity;
- the composition root constructs services and mounts features explicitly;
- CI regenerates Qt code before analysis and UI tests, catching stale or invalid assets;
- release builds repeat verification, deploy the same entry point, run the frozen executable, then produce release evidence.

See [UI-to-release workflow](docs/ui-to-release-workflow.md) for the extension contract.

## How it differs from related projects

Most alternatives are strong at one layer. This repository deliberately optimizes the seam between UI production, runtime ownership, and Windows delivery.

| Related project or approach | Primary strength | Difference and value here |
| --- | --- | --- |
| [Qt for Python examples](https://doc.qt.io/qtforpython-6/examples/index.html), [`pyside6-project`](https://doc.qt.io/qtforpython-6/tools/pyside-project.html), and [`pyside6-deploy`](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html) | Authoritative Qt APIs, UI/resource tools, project tooling, and deployment. | Uses those official tools as stages in one opinionated workflow, then adds feature mounting, runtime ownership, pre-package verification, frozen-app smoke testing, and release evidence. |
| [`SHIINASAMA/pyside-template`](https://github.com/SHIINASAMA/pyside-template) | Broad product-shell experience: Designer resources, qasync, themes, i18n, updates, packaging, and multiple CI systems. | Intentionally has a narrower product surface. Its focus is a reviewable Qt Widgets feature boundary, isolated background orchestration, compensating lifecycle transitions, and a traceable Windows artifact. |
| [`trin94/PySide6-project-template`](https://github.com/trin94/PySide6-project-template) | Qt Quick/QML prototyping, resources, internationalization, tests, and CI. | Targets Qt Widgets and a Designer-first feature workflow for engineering tools, with explicit external-process ownership rather than a QML application baseline. |
| [`Cheukfung/pyqt-fluent-widgets-template`](https://github.com/Cheukfung/pyqt-fluent-widgets-template) | Fluent UI, MVVM, lazy views, dependency injection, UI testing, and an installer. | Is visual-system agnostic. Feature composition and runtime services do not depend on a theme, navigation library, or product shell. |
| [PyInstaller](https://pyinstaller.org/en/stable/) or direct [Nuitka](https://nuitka.net/doc/user-manual.pdf) | Mature executable bundling and low-level build control. | Does not replace a bundler. It defines what happens before and after bundling; Qt's deployment wrapper is only the default build mechanism. |
| [qasync](https://pypi.org/project/qasync/) | Natural `async`/`await` on Qt's main event loop. | Uses a dedicated asyncio worker loop and explicit Qt signals so external work is isolated from the GUI loop. This makes the boundary visible and testable, at the cost of more explicit communication. |
| A generated Designer class imported directly by a monolithic window | Minimal setup for a small app. | Separates generated views, feature adapters, composition, infrastructure, and packaging. The extra boundary pays off when multiple contributors add features or the app owns failure-prone work. |

The project does **not** claim a new UI toolkit, compiler, dependency-injection framework, or visual system. Its advantage is a compact end-to-end convention that can be adopted whole or replaced stage by stage.

## Included engineering policies

- **Designer-first UI source:** editable `.ui` files stay separate from generated Python.
- **Explicit feature composition:** duplicate identities are rejected, mounting is ordered, and shutdown is reverse-ordered and idempotent.
- **Compiled asset boundary:** QSS and icons are embedded by Qt's resource system, avoiding developer-machine paths.
- **Failure-oriented lifecycle:** guarded transitions and transactional hooks compensate completed startup work when a later step fails.
- **Visible GUI-thread boundary:** a dedicated asyncio loop owns non-GUI work; immutable events return through Qt signals.
- **Process ownership:** subprocesses use argument-safe invocation, bounded parallelism, timeouts, structured output, and terminate-to-kill cancellation.
- **Atomic local state:** settings are validated and atomically replaced in per-user directories.
- **UI-aware CI:** Windows CI regenerates Qt modules and runs lint, strict typing, core tests, and headless Qt interaction tests on Python 3.12–3.14.
- **Traceable delivery:** releases build with `pyside6-deploy`, smoke-test the executable, optionally apply Authenticode signing, and emit a manifest, checksums, ZIP, and GitHub attestation.

## Trade-offs and non-goals

- The generated modules are committed so reviews and source distributions remain understandable; CI regeneration is the drift check. Teams preferring build-only generation can change this policy.
- Adding a visual feature requires a `.ui` file, a generated module, and a small adapter. That is more ceremony than constructing widgets inline.
- A worker-thread asyncio loop suits process-heavy tools. Choose qasync when coroutines should naturally share the Qt main loop.
- The baseline is Windows-first and does not include auto-update, crash reporting, analytics, localization, an installer UI, macOS notarization, or Linux packaging.
- PFX signing is an optional example, not a universal public-distribution recommendation; managed or hardware-backed signing should be plugged in for production as appropriate.
- This is infrastructure and a reference shell, not a finished application framework or UI design system.

## Repository layout

```text
ui/                         Designer-owned shell and feature forms
assets/                     QSS and source images
resources/                  Qt resource manifests
python/
  desktop_infra/
    generated/              pyside6-uic / pyside6-rcc outputs
    feature_modules/        UI adapters implementing the feature contract
    app.py                   composition root and application shell
    features.py              ordered feature mounting and shutdown
    ...                      lifecycle, settings, events, async services
  process_orchestration/    cancellable subprocess and target coordination
  main.py                    deployment entry point
tests/                       core, orchestration, and headless UI tests
scripts/                     Designer, generation, build, sign, package scripts
.github/workflows/           Windows CI and release pipelines
docs/                        public technical decisions
```

## Development

Python 3.12–3.14 and PowerShell are supported.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"

# Edit the shell, or pass ui\features\lifecycle.ui for a feature form.
.\scripts\open-designer.ps1

# Regenerate Python bindings and compiled Qt resources.
.\scripts\generate-qt.ps1

.\.venv\Scripts\python -m desktop_infra
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m mypy python
.\.venv\Scripts\python -m pytest
```

To add a feature, create its form under `ui/features`, add it to `generate-qt.ps1`, implement `FeatureModule`, and register it in `build_features`. The [workflow guide](docs/ui-to-release-workflow.md) describes the contract and review checkpoints.

## Build and release

```powershell
.\scripts\build-windows.ps1 -Version 0.1.0
./artifacts/PySide6WindowsDesktopInfra.exe --smoke-test
.\scripts\write-checksums.ps1 -ArtifactDirectory artifacts
.\scripts\package-windows.ps1 -Version 0.1.0
```

Tag pushes run the full GitHub Actions release flow. Signing is enabled only when the protected release environment supplies certificate secrets. See [Windows delivery](docs/windows-delivery.md).

## Further reading

- [Application architecture](docs/architecture.md)
- [UI-to-release workflow](docs/ui-to-release-workflow.md)
- [Background tasks and subprocess ownership](docs/background-tasks.md)
- [Windows delivery pipeline](docs/windows-delivery.md)

## License

[MIT](LICENSE)
