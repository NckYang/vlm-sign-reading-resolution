param(
    [string]$Server = '.hw3-runtime/llama-api/llama-server.exe',
    [string]$Output = 'pilot/results',
    [int]$Port = 8098,
    [int]$GpuLayers = 99,
    [ValidateRange(0, 3072)]
    [int]$ImageMinTokens = 0,
    [string]$Manifest = 'pilot/manifest.csv',
    [string]$Conditions = 'full,boxed',
    [string]$PromptFile,
    [string]$Model = '.hw3-runtime/qwen.gguf',
    [string]$Mmproj = '.hw3-runtime/mmproj.gguf',
    [string]$ModelName = 'Qwen2.5-VL-3B-Instruct-Q4_K_M',
    [switch]$Directional
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectRoot
try {
    $runtimeExe = (Get-Item -LiteralPath $Server).FullName
    Get-Item -LiteralPath $Model, $Mmproj | Out-Null
    New-Item -ItemType Directory -Force -Path $Output | Out-Null
    $stdoutLog = Join-Path $Output 'server.stdout.log'
    $stderrLog = Join-Path $Output 'server.log'
    $runtimeArgs = @(
        '-m', ('"' + $Model + '"'),
        '--mmproj', ('"' + $Mmproj + '"'),
        '--host', '127.0.0.1', '--port', $Port, '-ngl', $GpuLayers,
        '-c', '3072', '-np', '1', '--alias', $ModelName
    )
    if ($ImageMinTokens -gt 0) {
        $runtimeArgs += @('--image-min-tokens', $ImageMinTokens)
    }
    $serverProcess = Start-Process -FilePath $runtimeExe -ArgumentList $runtimeArgs `
        -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    try {
        $ready = $false
        for ($attempt = 0; $attempt -lt 180; $attempt++) {
            if ($serverProcess.HasExited) {
                throw "llama.cpp exited with status $($serverProcess.ExitCode). See $stderrLog"
            }
            try {
                $health = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/health" -TimeoutSec 2
                if ($health.status -eq 'ok') {
                    $ready = $true
                    break
                }
            } catch {
                Start-Sleep -Seconds 1
            }
        }
        if (-not $ready) { throw "llama.cpp did not start. See $stderrLog" }
        $evaluationArgs = @('--use-running-server', '--port', $Port, '--output', $Output,
            '--manifest', $Manifest, '--conditions', $Conditions, '--model-name', $ModelName)
        if ($PromptFile) { $evaluationArgs += @('--prompt-file', $PromptFile) }
        if ($Directional) { $evaluationArgs += '--directional' }
        python pilot/evaluate.py @evaluationArgs
        if ($LASTEXITCODE -ne 0) { throw "Evaluation failed with status $LASTEXITCODE" }
    } finally {
        if (-not $serverProcess.HasExited) {
            Stop-Process -InputObject $serverProcess
        }
    }
} finally {
    Pop-Location
}
