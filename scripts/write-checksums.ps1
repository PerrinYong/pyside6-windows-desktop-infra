[CmdletBinding()]
param(
    [string]$ArtifactDirectory = "artifacts"
)

$ErrorActionPreference = "Stop"
$directory = (Resolve-Path $ArtifactDirectory).Path
$checksumFile = Join-Path $directory "SHA256SUMS.txt"
$lines = Get-ChildItem -LiteralPath $directory -File |
    Where-Object { $_.Name -ne "SHA256SUMS.txt" } |
    Sort-Object Name |
    ForEach-Object {
        $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        "$hash  $($_.Name)"
    }
$lines | Set-Content -LiteralPath $checksumFile -Encoding ascii
