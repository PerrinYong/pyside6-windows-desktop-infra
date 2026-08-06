# Windows delivery pipeline

The delivery pipeline turns the same verified UI and Python inputs into a traceable portable Windows package.

```mermaid
flowchart LR
    Source["Forms, assets, Python"] --> Generate["Regenerate Qt modules"]
    Generate --> Check["Ruff + mypy + pytest"]
    Check --> Build["pyside6-deploy"]
    Build --> Manifest["Input-hash manifest"]
    Manifest --> Smoke["Frozen executable smoke test"]
    Smoke --> Sign["Optional Authenticode"]
    Sign --> Hash["Post-signing SHA-256"]
    Hash --> Zip["Versioned portable ZIP"]
    Zip --> Attest["GitHub artifact attestation"]
```

## Build stages

1. Test on Python 3.12, 3.13, and 3.14 using Windows runners and an offscreen Qt platform.
2. Regenerate `.ui` and `.qrc` outputs before static analysis and tests.
3. Build on Python 3.14 with Qt's `pyside6-deploy`, which drives Nuitka and collects Qt plugins.
4. Emit a manifest containing the version, Python version, commit, build time, and hashes of Qt source inputs.
5. Launch the packaged executable through its normal composition path and request an automatic Qt shutdown.
6. Optionally sign the executable in a protected GitHub environment.
7. Generate SHA-256 checksums after signing and include them in a versioned portable ZIP.
8. For tag builds, attest the ZIP and publish it through GitHub Releases.

## Why `pyside6-deploy`

Direct Nuitka commands expose Qt plugin and data-file details to local scripts. `pyside6-deploy` is distributed with Qt for Python and derives the Nuitka configuration from the application entry point. The project treats it as a replaceable mechanism: local scripts still own validation, output selection, versioning, manifesting, signing, packaging, and publication policy.

## Package contract

The portable archive is named `PySide6WindowsDesktopInfra-<version>-windows-x64.zip` and contains:

- `PySide6WindowsDesktopInfra.exe`;
- `build-manifest.json`; and
- `SHA256SUMS.txt` created after optional signing.

The workflow also publishes a final checksum file that covers the executable, manifest, and ZIP. The manifest's `qt_inputs` field connects the packaged application to the exact `.ui`, `.qrc`, QSS, and image inputs used by the build.

## Signing profiles and current limitation

The included workflow demonstrates PFX-based Authenticode signing and expects these secrets in a protected `windows-release` environment:

- `WINDOWS_CERTIFICATE_BASE64`: base64-encoded PFX content;
- `WINDOWS_CERTIFICATE_PASSWORD`: PFX password.

Unsigned manual builds remain possible when the secrets are absent. PFX signing is useful for development certificates and controlled enterprise distribution, but it is not presented as the universal public-distribution default. Public publishers should consider a managed or hardware-backed signing service and can replace the signing step without changing the rest of the pipeline.

## Reproducibility boundary

Windows code signatures contain timestamps and Nuitka compiles native code, so artifacts are not expected to be bit-for-bit identical across toolchain updates. Reproducibility here means that the source revision, version, commands, Python baseline, editable Qt input hashes, build time, and final artifact hashes are recorded, and the build has no dependency on developer-machine absolute paths.
