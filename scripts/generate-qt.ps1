[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$repository = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$generatedDirectory = Join-Path $repository "python\desktop_infra\generated"
$uic = Get-Command "pyside6-uic" -ErrorAction Stop
$rcc = Get-Command "pyside6-rcc" -ErrorAction Stop

New-Item -ItemType Directory -Path $generatedDirectory -Force | Out-Null

$forms = @(
    @{
        Input = Join-Path $repository "ui\main_window.ui"
        Output = Join-Path $generatedDirectory "ui_main_window.py"
    },
    @{
        Input = Join-Path $repository "ui\features\lifecycle.ui"
        Output = Join-Path $generatedDirectory "ui_lifecycle_feature.py"
    }
)

foreach ($form in $forms) {
    & $uic.Source $form.Input -o $form.Output
    if ($LASTEXITCODE -ne 0) {
        throw "pyside6-uic failed for $($form.Input)"
    }
}

& $rcc.Source --format-version 1 (Join-Path $repository "resources\app.qrc") `
    -o (Join-Path $generatedDirectory "resources_rc.py")
if ($LASTEXITCODE -ne 0) {
    throw "pyside6-rcc failed"
}

Write-Host "Generated Qt modules in $generatedDirectory"
