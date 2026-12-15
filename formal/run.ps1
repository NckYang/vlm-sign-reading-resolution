$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $root
try {
    $artifacts = @('formal/PROTOCOL.md', 'formal/placements.csv', 'formal/manifest.csv',
                   'formal/prompt.txt', 'formal/sources.json')
    $lockPath = 'formal/input-lock.json'
    $hashes = [ordered]@{}
    foreach ($name in $artifacts) {
        $hashes[$name] = (Get-FileHash -LiteralPath $name).Hash
    }
    if (Test-Path -LiteralPath $lockPath) {
        $record = Get-Content -LiteralPath $lockPath -Raw | ConvertFrom-Json
        foreach ($name in $artifacts) {
            if ($record.PSObject.Properties[$name].Value -ne $hashes[$name]) {
                throw "Formal input changed: $name"
            }
        }
    } else {
        $hashes | ConvertTo-Json | Set-Content -LiteralPath $lockPath -Encoding ASCII
    }
    $formalSettings = @{
        Output = 'formal/results'
        Manifest = 'formal/manifest.csv'
        Conditions = 'full,half,quarter'
        PromptFile = 'formal/prompt.txt'
        Model = '.hw3-runtime/range-gemma-q4.gguf'
        Mmproj = '.hw3-runtime/gemma-mmproj.gguf'
        ModelName = 'Gemma-3-4B-IT-Q4_K_M'
    }
    & '.\pilot\run.ps1' @formalSettings
    python formal/analyze.py
    if ($LASTEXITCODE -ne 0) { throw "Formal analysis failed: $LASTEXITCODE" }
} finally {
    Pop-Location
}
