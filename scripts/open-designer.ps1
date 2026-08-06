[CmdletBinding()]
param(
    [string]$UiFile = "ui\main_window.ui"
)

$ErrorActionPreference = "Stop"
$repository = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$uiRoot = (Resolve-Path (Join-Path $repository "ui")).Path
$candidate = [IO.Path]::GetFullPath((Join-Path $repository $UiFile))
if (-not $candidate.StartsWith($uiRoot + [IO.Path]::DirectorySeparatorChar,
        [StringComparison]::OrdinalIgnoreCase)) {
    throw "UI file must stay inside $uiRoot"
}
if (-not (Test-Path -LiteralPath $candidate)) {
    throw "UI file not found: $candidate"
}

$designer = Get-Command "pyside6-designer" -ErrorAction Stop
& $designer.Source $candidate
