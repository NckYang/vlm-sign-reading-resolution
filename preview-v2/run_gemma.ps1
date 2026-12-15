param(
    [string]$OutputRoot = 'preview-v2/gemma-originals',
    [string]$Model = '.hw3-runtime/range-gemma-q4.gguf'
)

$ErrorActionPreference = 'Stop'
$workspace = Split-Path -Parent $PSScriptRoot
$runPilot = Join-Path $workspace 'pilot/run.ps1'
Push-Location -LiteralPath $workspace
try {
    $gemma = @{
        Model = $Model
        Mmproj = '.hw3-runtime/gemma-mmproj.gguf'
        ModelName = 'Gemma-3-4B-IT-Q4_K_M'
        Conditions = 'full'
    }
    & $runPilot @gemma -Manifest 'preview-v2/development/manifest.csv' `
        -Output (Join-Path $OutputRoot 'development')
    & $runPilot @gemma -Manifest 'preview-v2/quality-pilot/manifest.csv' `
        -Output (Join-Path $OutputRoot 'preview')
} finally {
    Pop-Location
}
