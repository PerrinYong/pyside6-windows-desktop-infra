[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidatePattern('^[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.-]+)?$')]
    [string]$Version,

    [string]$ArtifactDirectory = "artifacts"
)

$ErrorActionPreference = "Stop"
$repository = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$artifactPath = [IO.Path]::GetFullPath((Join-Path $repository $ArtifactDirectory))
$repositoryPrefix = $repository.TrimEnd("\", "/") + [IO.Path]::DirectorySeparatorChar
if (-not $artifactPath.StartsWith($repositoryPrefix, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Artifact directory must stay inside the repository."
}

New-Item -ItemType Directory -Path $artifactPath -Force | Out-Null
$entryPoint = Join-Path $repository "python\main.py"
$specFile = Join-Path $repository "python\pysidedeploy.spec"
$buildStartedAt = [DateTime]::UtcNow

Push-Location $repository
try {
    & (Join-Path $repository "scripts\generate-qt.ps1")
    if (-not (Test-Path -LiteralPath $specFile)) {
        pyside6-deploy $entryPoint --name PySide6WindowsDesktopInfra --init --force
        if ($LASTEXITCODE -ne 0) {
            throw "pyside6-deploy --init failed"
        }
    }
    $specContent = [IO.File]::ReadAllText($specFile)
    if ($specContent -notmatch '--assume-yes-for-downloads') {
        $specContent = [regex]::Replace(
            $specContent,
            '(?m)^(extra_args\s*=\s*[^\r\n]*)',
            '$1 --assume-yes-for-downloads'
        )
        [IO.File]::WriteAllText($specFile, $specContent, [Text.UTF8Encoding]::new($false))
    }
    pyside6-deploy $entryPoint --name PySide6WindowsDesktopInfra --force
    if ($LASTEXITCODE -ne 0) {
        throw "pyside6-deploy failed"
    }

    $executable = Get-ChildItem -Path $repository -Filter "PySide6WindowsDesktopInfra.exe" -Recurse |
        Where-Object { -not $_.FullName.StartsWith($artifactPath, [StringComparison]::OrdinalIgnoreCase) } |
        Where-Object { $_.LastWriteTimeUtc -ge $buildStartedAt.AddSeconds(-2) } |
        Sort-Object LastWriteTimeUtc -Descending |
        Select-Object -First 1
    if ($null -eq $executable) {
        throw "pyside6-deploy completed without producing PySide6WindowsDesktopInfra.exe"
    }

    Copy-Item -LiteralPath $executable.FullName -Destination (Join-Path $artifactPath $executable.Name) -Force
    $inputRoots = @("ui", "resources", "assets")
    $inputHashes = foreach ($inputRoot in $inputRoots) {
        Get-ChildItem -LiteralPath (Join-Path $repository $inputRoot) -Recurse -File |
            Sort-Object FullName |
            ForEach-Object {
                [ordered]@{
                    path = $_.FullName.Substring($repository.Length + 1).Replace("\", "/")
                    sha256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
                }
            }
    }
    $commit = $env:GITHUB_SHA
    if (-not $commit) {
        $commit = (& git rev-parse HEAD 2>$null)
        if ($LASTEXITCODE -ne 0) {
            $commit = "unknown"
        }
    }
    $manifest = [ordered]@{
        name = "PySide6WindowsDesktopInfra"
        version = $Version
        platform = "windows-x64"
        python = (& python --version 2>&1).ToString()
        built_at_utc = [DateTime]::UtcNow.ToString("o")
        commit = $commit
        qt_inputs = @($inputHashes)
    }
    $manifest | ConvertTo-Json | Set-Content -Path (Join-Path $artifactPath "build-manifest.json") -Encoding utf8
}
finally {
    Pop-Location
}
