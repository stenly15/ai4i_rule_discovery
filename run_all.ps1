# The whole Data Science experiment, in order. Every step skips finished runs, so you can stop and start again.
# Run from PowerShell:  powershell -ExecutionPolicy Bypass -File .\run_all.ps1
# Options:              -Datasets hdf,pwf,osf,twf   -Workers 2
param([string]$Datasets = "all", [int]$Workers = 3)
Set-Location $PSScriptRoot

function Step([string]$Title, [string[]]$CmdArgs) {
    Write-Host ""
    Write-Host "== $Title"
    & python @CmdArgs
    if ($LASTEXITCODE -ne 0) { Write-Host "Stopped: '$Title' failed (see the message above)."; exit 1 }
}

Step "1. Task files from data\ai4i\ai4i2020.csv" @("scripts/prep_ai4i.py")
Step "2. Prompts and budget (no LLM calls)"      @("scripts/run_sensef.py", "--datasets", $Datasets, "--dry-run")
Step "3. SENSE-F, LLM"                           @("scripts/run_sensef.py", "--datasets", $Datasets, "--mode", "fuzzy", "--workers", "$Workers", "--quiet")
Step "4. Crisp SENSE, LLM"                       @("scripts/run_sensef.py", "--datasets", $Datasets, "--mode", "crisp", "--workers", "$Workers", "--quiet")
Step "5. Crisp SENSE, names hidden"              @("scripts/run_sensef.py", "--datasets", $Datasets, "--mode", "crisp", "--anonymize", "--workers", "$Workers", "--quiet")
Step "6. SENSE-F, random proposals (no LLM)"     @("scripts/run_sensef.py", "--datasets", $Datasets, "--mode", "fuzzy", "--proposer", "random", "--workers", "$Workers", "--quiet")
Step "7. Crisp SENSE, random proposals (no LLM)" @("scripts/run_sensef.py", "--datasets", $Datasets, "--mode", "crisp", "--proposer", "random", "--workers", "$Workers", "--quiet")
Step "8. Baselines"                              @("scripts/run_baselines.py", "--datasets", $Datasets)
Step "9. Tables and figures"                     @("scripts/analyze.py")
Step "10. Rule recovery"                         @("scripts/score_ai4i.py")

Write-Host ""
Write-Host "Done. Results are in results\analysis\ (start with rule_recovery.md)."
