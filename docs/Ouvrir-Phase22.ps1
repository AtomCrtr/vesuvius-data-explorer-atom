param(
    [ValidatePattern('^Frag[1-6]-[0-5]$')][string]$Zone = 'Frag3-1',
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
if (!(Test-Path -LiteralPath (Join-Path $repo "data/phase22/$Zone.npz"))) {
    throw "Zone indisponible : $Zone. Reproduire les cartes de phase 22."
}
Push-Location -LiteralPath $repo
try {
    & $Python docs/validation/phase22.py show $Zone
    if ($LASTEXITCODE -ne 0) { throw "Échec de la vue napari." }
} finally { Pop-Location }
