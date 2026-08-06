# UI-to-release workflow

This workflow keeps visual editing productive without allowing generated UI code, feature behavior, runtime services, and packaging to collapse into one layer.

## 1. Edit source assets

Open the application shell:

```powershell
.\scripts\open-designer.ps1
```

Open a feature form:

```powershell
.\scripts\open-designer.ps1 -UiFile ui\features\lifecycle.ui
```

The script only accepts files below `ui`. Forms, QSS, SVGs, and `resources/app.qrc` are source-controlled inputs. Use stable Qt object names because adapters and UI tests address widgets through those names.

## 2. Generate bindings and resources

```powershell
.\scripts\generate-qt.ps1
```

The script runs `pyside6-uic` for forms and `pyside6-rcc` for the resource manifest. Outputs live under `python/desktop_infra/generated` and must not be edited by hand. Add every new form explicitly to the script so the build inputs remain reviewable.

Committing the generated files is the default policy. It makes UI changes visible in reviews and keeps source archives runnable. CI regeneration catches incompatible or stale generated outputs.

## 3. Connect a feature

A feature adapter:

1. constructs its generated `Ui_*` class;
2. receives services explicitly;
3. connects widget signals to behavior;
4. implements `feature_id`, `title`, `widget`, and `shutdown`; and
5. owns and releases its subscriptions.

Register it in `build_features`. The registry rejects duplicate identities, mounts in registration order, and shuts down in reverse order. It deliberately avoids runtime module scanning so dependency and startup changes stay visible in code review.

## 4. Verify the interaction boundary

Pure logic is tested without Qt. Feature adapters use `pytest-qt` with `QT_QPA_PLATFORM=offscreen` to verify generated widget names, signal wiring, state changes, and shell mounting. This catches a common failure mode where a Designer refactor compiles but silently disconnects application behavior.

Run the local verification sequence:

```powershell
.\scripts\generate-qt.ps1
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m mypy python
.\.venv\Scripts\python -m pytest
```

## 5. Build the Windows asset

`build-windows.ps1` regenerates Qt inputs before invoking `pyside6-deploy`. It selects the executable produced by the current build and emits `build-manifest.json`, including the source commit, toolchain information, and SHA-256 hashes of forms, resource manifests, and source assets.

The release workflow then:

1. runs the full verification sequence;
2. builds the executable;
3. launches the frozen application with `--smoke-test`;
4. optionally signs the executable;
5. writes post-signing checksums;
6. creates a versioned portable ZIP;
7. attests the ZIP for tag releases; and
8. publishes workflow and GitHub release artifacts.

The smoke-test switch follows the normal composition path and exits through Qt after startup. It verifies substantially more than checking that a file exists, while remaining safe for unattended CI.

## Review checklist

- Are editable assets under `ui`, `assets`, or `resources`, with no absolute paths?
- Was generation rerun, and are generated diffs consistent with the source asset change?
- Does behavior live outside generated modules?
- Are new dependencies provided by the composition root rather than imported globals?
- Does the feature release subscriptions and owned work during shutdown?
- Is the UI behavior covered by a headless interaction test?
- Will the resource be embedded and included in the manifest input hashes?
