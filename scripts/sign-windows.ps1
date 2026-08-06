[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string]$File,

    [Parameter(Mandatory)]
    [string]$Certificate,

    [string]$TimestampUrl = "http://timestamp.digicert.com"
)

$ErrorActionPreference = "Stop"
$target = (Resolve-Path $File).Path
$certificatePath = (Resolve-Path $Certificate).Path
if (-not $env:WINDOWS_CERTIFICATE_PASSWORD) {
    throw "WINDOWS_CERTIFICATE_PASSWORD is required."
}

$kitsRoot = Join-Path ${env:ProgramFiles(x86)} "Windows Kits\10\bin"
$signTool = Get-ChildItem -Path $kitsRoot -Filter signtool.exe -Recurse |
    Where-Object { $_.FullName -match '\\x64\\signtool\.exe$' } |
    Sort-Object FullName -Descending |
    Select-Object -First 1
if ($null -eq $signTool) {
    throw "signtool.exe was not found in the Windows SDK."
}

& $signTool.FullName sign /fd SHA256 /td SHA256 /tr $TimestampUrl `
    /f $certificatePath /p $env:WINDOWS_CERTIFICATE_PASSWORD $target
if ($LASTEXITCODE -ne 0) {
    throw "signtool failed with exit code $LASTEXITCODE"
}
