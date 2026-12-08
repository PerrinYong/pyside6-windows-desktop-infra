# PySide6 Windows Desktop Infra

English | [简体中文](README.zh-CN.md)

[![Windows CI](https://github.com/PerrinYong/pyside6-windows-desktop-infra/actions/workflows/ci.yml/badge.svg)](https://github.com/PerrinYong/pyside6-windows-desktop-infra/actions/workflows/ci.yml)
[![Windows Release](https://github.com/PerrinYong/pyside6-windows-desktop-infra/actions/workflows/windows-release.yml/badge.svg)](https://github.com/PerrinYong/pyside6-windows-desktop-infra/releases)
[![Python 3.12–3.14](https://img.shields.io/badge/python-3.12--3.14-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![PySide6 6.11](https://img.shields.io/badge/PySide6-6.11-41CD52?logo=qt&logoColor=white)](https://pypi.org/project/PySide6/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Windows-first engineering baseline and **GitHub template repository** that carries a PySide6 desktop application from **visual Qt Designer `.ui` editing**, through **modular feature composition and isolated background/subprocess work**, to a **smoke-tested, package-ready Windows executable**.

> **Start or inspect immediately:** Click **`Use this template`** at the top of the repository to bootstrap a new Windows tool, or inspect a real packaged Windows artifact (`ZIP` + `SHA-256` checksums + build manifest + GitHub Artifact Attestation) in **[Releases](https://github.com/PerrinYong/pyside6-windows-desktop-infra/releases)**.

This repository is built for **process-owning engineering tools** rather than content-oriented consumer apps: launchers, hardware/device utilities, local service consoles, data workbenches, test harnesses, and desktop tools that coordinate long-running or external processes.

Current baseline: [PySide6 6.11.1](https://pypi.org/project/PySide6/) on Python 3.12–3.14, Qt Widgets/Designer, `pytest-qt`, `pyside6-deploy`, and Windows GitHub Actions.

![PySide6 Windows Desktop Infra reference shell showing modular Qt Designer feature mounting, guarded lifecycle transitions, and isolated activity logging](assets/windows-reference-shell.png)

*Above: The executable reference shell (`python -m desktop_infra`) running compiled Qt `.ui` / `.qrc` assets, explicit `FeatureRegistry` mounting, guarded `StateMachine` transitions, and off-GUI `AsyncioService` wiring.*

## Quick start (run the reference shell in 60 seconds)

Requires Python 3.12–3.14 and PowerShell on Windows:

```powershell
git clone https://github.com/PerrinYong/pyside6-windows-desktop-infra.git
cd pyside6-windows-desktop-infra
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m desktop_infra
```

## The problem it solves

PySide6 provides mature UI bindings and deployment wrappers, but a production desktop team still has to define how the pieces cooperate:

- designers and developers need a repeatable `.ui` editing and code-generation contract;
- features must join a common shell without turning the entry point into a global manager;
- resources must behave identically from source and from a frozen `.exe`;
- background jobs and subprocesses must neither freeze nor outlive the GUI;
- startup, failure compensation, shutdown, and local settings need explicit ownership;
- CI must test the exact generated inputs that are actually packaged; and
- a Windows release needs frozen-executable smoke tests, optional signing, checksums, provenance, and a predictable archive layout.

This project supplies that missing engineering contract as a compact, executable reference implementation.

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

The main value is not any single box. It is the checked-in convention connecting them:

- `.ui`, `.qrc`, QSS, and images are the editable source assets;
- generated Python is deterministic build input and is never hand-edited;
- each feature owns a Designer view plus a thin adapter and declares a stable identity;
- the composition root constructs services and mounts features explicitly;
- CI regenerates Qt code before static analysis and UI tests, catching stale or invalid assets;
- release builds repeat verification, deploy the same entry point, run `--smoke-test` against the frozen executable, then emit release evidence.

See [UI-to-release workflow](docs/ui-to-release-workflow.md) for the extension contract.

## How it differs from related projects

Most alternatives optimize one layer. This repository deliberately optimizes the seam between UI production, runtime ownership, and Windows delivery.

| Related project or approach | Primary strength | Difference and value here |
| --- | --- | --- |
| [Qt for Python examples](https://doc.qt.io/qtforpython-6/examples/index.html), [`pyside6-project`](https://doc.qt.io/qtforpython-6/tools/pyside-project.html), and [`pyside6-deploy`](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html) | Authoritative Qt APIs, UI/resource tools, project tooling, and deployment. | Uses those official tools as stages in one opinionated workflow, then adds feature mounting, runtime ownership, pre-package verification, frozen-app smoke testing, and release evidence. |
| [`SHIINASAMA/pyside-template`](https://github.com/SHIINASAMA/pyside-template) | Broad product-shell experience: Designer resources, qasync, themes, i18n, updates, packaging, and multiple CI systems. | Intentionally maintains a narrower product surface focused on reviewable Qt Widgets feature boundaries, isolated background orchestration, compensating lifecycle transitions, and traceable Windows artifacts. |
| [`trin94/PySide6-project-template`](https://github.com/trin94/PySide6-project-template) | Qt Quick/QML prototyping, resources, internationalization, tests, and CI. | Targets Qt Widgets and a Designer-first feature workflow for engineering tools, with explicit external-process ownership rather than a QML baseline. |
| [`Cheukfung/pyqt-fluent-widgets-template`](https://github.com/Cheukfung/pyqt-fluent-widgets-template) | Fluent UI, MVVM, lazy views, dependency injection, UI testing, and an installer. | Stays visual-system agnostic: feature composition and runtime services do not depend on a third-party theme, navigation library, or product shell. |
| [PyInstaller](https://pyinstaller.org/en/stable/) or direct [Nuitka](https://nuitka.net/doc/user-manual.pdf) | Mature executable bundling and low-level build control. | Does not replace a bundler. It defines what happens before and after bundling; Qt's deployment wrapper is simply the default build mechanism. |
| [qasync](https://pypi.org/project/qasync/) | Natural `async`/`await` on Qt's main event loop. | Runs a dedicated asyncio worker loop on a background thread with explicit Qt signals so external work is isolated from the GUI loop—making thread boundaries visible and testable. |
| A generated Designer class imported directly by a monolithic window | Minimal setup for a small script. | Separates generated views, feature adapters, composition, infrastructure, and packaging so multi-contributor tools with failure-prone external tasks stay maintainable. |

The project does **not** claim a new UI toolkit, compiler, dependency-injection framework, or visual design system. Its value is an end-to-end convention that can be adopted whole or replaced stage by stage.

## Included engineering policies

- **Designer-first UI source:** editable `.ui` files stay strictly separate from generated Python.
- **Explicit feature composition:** duplicate identities are rejected, mounting is ordered, and shutdown is reverse-ordered and idempotent.
- **Compiled asset boundary:** QSS and icons are embedded via Qt's resource system (`:/infra/...`), eliminating developer-machine path assumptions.
- **Failure-oriented lifecycle:** guarded transitions and transactional hooks compensate completed startup steps when a later stage fails.
- **Visible GUI-thread boundary:** a dedicated asyncio worker thread owns non-GUI work; immutable events cross back via Qt signals.
- **Subprocess ownership:** argument-safe invocation, bounded concurrency, timeouts, structured output capture, and graceful terminate-to-kill escalation.
- **Atomic local state:** per-user JSON settings are validated and atomically replaced on disk.
- **UI-aware CI:** Windows CI regenerates Qt modules and runs `ruff`, `mypy --strict`, core unit tests, and headless `pytest-qt` interaction tests across Python 3.12–3.14.
- **Traceable delivery:** release builds compile with `pyside6-deploy`, smoke-test the frozen `.exe`, optionally apply Authenticode signing, and publish a manifest, SHA-256 checksums, portable ZIP, and GitHub provenance attestation.

## Trade-offs and non-goals

- Generated modules are committed so code reviews and source checkouts stay transparent; CI regeneration acts as the drift gate. Teams preferring build-only generation can adjust this policy.
- Adding a visual feature requires a `.ui` file, a generated module, and a small adapter—more ceremony than inline widget construction, paying off as features scale.
- A worker-thread asyncio loop suits process-heavy engineering tools. Prefer `qasync` when coroutines should share Qt's main loop directly.
- The baseline is Windows-first and intentionally omits auto-update, crash telemetry, analytics, i18n, installer wizards, macOS notarization, and Linux packaging.
- PFX signing is provided as an optional workflow stage; production public distribution should plug in hardware-backed or cloud KMS signing as appropriate.

## Repository layout

```text
ui/                         Designer-owned shell and feature .ui forms
assets/                     QSS stylesheet, app icon, and screenshots
resources/                  Qt .qrc resource manifests
python/
  desktop_infra/
    generated/              Deterministic pyside6-uic / pyside6-rcc outputs
    feature_modules/        Thin UI adapters implementing the feature contract
    app.py                  Composition root and application shell
    features.py             Ordered feature mounting and reverse shutdown
    ...                     Lifecycle state machine, settings, events, async worker
  process_orchestration/    Cancellable subprocess and target coordination
  main.py                   Deployment entry point
tests/                      Core, process orchestration, and headless pytest-qt tests
scripts/                    Designer launcher, Qt codegen, build, sign, package scripts
.github/workflows/          Windows matrix CI and automated release pipeline
docs/                       Architecture and operational design notes
```

## Development & adding features

```powershell
# Open Qt Designer on the main shell (or pass ui\features\lifecycle.ui)
.\scripts\open-designer.ps1

# Regenerate Python bindings and compiled Qt resources after editing .ui / .qrc
.\scripts\generate-qt.ps1

# Run full local verification matching CI
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m mypy python
.\.venv\Scripts\python -m pytest
```

To mount a new feature, create its `.ui` form under `ui/features`, register it in `scripts/generate-qt.ps1`, implement `FeatureModule`, and wire it in `build_features`. See the [UI-to-release workflow guide](docs/ui-to-release-workflow.md) for review checkpoints.

## Build and release

```powershell
.\scripts\build-windows.ps1 -Version 0.1.0
./artifacts/PySide6WindowsDesktopInfra.exe --smoke-test
.\scripts\write-checksums.ps1 -ArtifactDirectory artifacts
.\scripts\package-windows.ps1 -Version 0.1.0
```

Pushing a `v*` tag triggers [`.github/workflows/windows-release.yml`](.github/workflows/windows-release.yml) to verify, bundle, smoke-test, attest, and publish the Windows release archive. Authenticode signing activates automatically when certificate secrets are configured in the `windows-release` environment. See [Windows delivery](docs/windows-delivery.md).

## Further reading & ecosystem

- [Application architecture](docs/architecture.md)
- [UI-to-release workflow](docs/ui-to-release-workflow.md)
- [Background tasks and subprocess ownership](docs/background-tasks.md)
- [Windows delivery pipeline](docs/windows-delivery.md)
- Author's engineering essays and cross-platform delivery notes: [Perrin Yong (pystone.net)](https://www.pystone.net/en/profile/)

## License

[MIT](LICENSE)
