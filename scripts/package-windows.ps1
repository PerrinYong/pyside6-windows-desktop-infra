[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidatePattern('^[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.-]+)?$')]
    [string]$Version,

    [string]$ArtifactDirectory = "artifacts"
)

$ErrorActionPreference = "Stop"
$repository = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$artifactPath = (Resolve-Path (Join-Path $repository $ArtifactDirectory)).Path
$repositoryPrefix = $repository.TrimEnd("\", "/") + [IO.Path]::DirectorySeparatorChar
if (-not $artifactPath.StartsWith($repositoryPrefix, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Artifact directory must stay inside the repository."
}

$requiredFiles = @(
    (Join-Path $artifactPath "PySide6WindowsDesktopInfra.exe"),
    (Join-Path $artifactPath "build-manifest.json"),
    (Join-Path $artifactPath "SHA256SUMS.txt")
)
foreach ($requiredFile in $requiredFiles) {
    if (-not (Test-Path -LiteralPath $requiredFile)) {
        throw "Required package input not found: $requiredFile"
    }
}

$packageName = "PySide6WindowsDesktopInfra-$Version-windows-x64"
$stagingPath = Join-Path ([IO.Path]::GetTempPath()) "$packageName-$([guid]::NewGuid())"
$archivePath = Join-Path $artifactPath "$packageName.zip"

try {
    New-Item -ItemType Directory -Path $stagingPath | Out-Null
    foreach ($requiredFile in $requiredFiles) {
        Copy-Item -LiteralPath $requiredFile -Destination $stagingPath
    }
    Compress-Archive -Path (Join-Path $stagingPath "*") -DestinationPath $archivePath -Force
}
finally {
    if ([IO.Directory]::Exists($stagingPath)) {
        [IO.Directory]::Delete($stagingPath, $true)
    }
}

Write-Host "Created $archivePath"
