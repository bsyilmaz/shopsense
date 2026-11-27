# ShopSense – final run (Windows PowerShell). Owner: Bayram.
# Produces every number for the report from our own runs, in the right order.
#
#   Part 1 (about 20–40 min on a laptop CPU):   .\scripts\final_run.ps1
#   then fill judge_correct / judge_invented in results\explanation_check.csv by hand (~20 min)
#   Part 2 (1 min):                              .\scripts\final_run.ps1 -Part 2
#
# Needs: the two ESCI files in data\ (see data\README.md) and OPENAI_API_KEY in .env.
# If PowerShell blocks the script: Set-ExecutionPolicy -Scope Process Bypass

param([int]$Part = 1)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
function Step($msg) { Write-Host "`n==== $msg ====" -ForegroundColor Cyan }
function Run { & python @args; if ($LASTEXITCODE -ne 0) { throw "python $args failed (exit $LASTEXITCODE)" } }

if ($Part -eq 1) {
    Step "1/7 Update code";               git checkout main; git pull
    Step "2/7 Install packages";          Run -m pip install -q -r requirements.txt
    if (-not (Test-Path "data\shopping_queries_dataset_products.parquet")) { throw "ESCI files missing in data\ – see data\README.md" }
    Step "3/7 Prepare data (dev/test split)"; Run -m src.data.prepare_esci
    Step "4/7 Tests";                     Run -m pytest -q
    Step "5/7 Evaluation – dev split (tuning record)"; Run -m src.eval.run_eval --split dev
    Step "6/7 Evaluation – TEST split (final table)";  Run -m src.eval.run_eval
    Step "7/7 Failure examples + explanation check";   Run -m src.value.failure_examples
    if (Select-String -Path ".env" -Pattern "^OPENAI_API_KEY=\S+" -Quiet -ErrorAction SilentlyContinue) {
        Run -m src.explain.check_explanations generate
        Write-Host "`nNEXT: open results\explanation_check.csv, fill judge_correct (correct/partial/wrong) and judge_invented (yes/no) for every row, save, then run:  .\scripts\final_run.ps1 -Part 2" -ForegroundColor Yellow
    } else {
        Write-Host "`nNo OPENAI_API_KEY in .env – skipped the explanation check. Add the key and run:  python -m src.explain.check_explanations generate" -ForegroundColor Yellow
    }
}
else {
    Step "Explanation summary";  Run -m src.explain.check_explanations summarize
    Step "Gain & Value";         Run -m src.value.gain_value
    Write-Host "`nDone. Results are in results\ – tell Claude, it reads them and fills the report." -ForegroundColor Green
}
