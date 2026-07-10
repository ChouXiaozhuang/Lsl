$ErrorActionPreference = "Stop"
$Host.UI.RawUI.WindowTitle = "E-Commerce Analysis & Resume Generator"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectDir = Join-Path $ScriptDir "ecommerce_analysis"
$ResumeDir  = Join-Path $ScriptDir "resume"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   Ecommerce Analysis + Resume Generator" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path $ProjectDir)) {
    Write-Host "[ERROR] Project directory not found: $ProjectDir" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Clean up stale alt files from previous runs
Get-ChildItem -LiteralPath $ProjectDir -Filter "analysis_report_*.docx" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue

Set-Location $ProjectDir

# Step 1: Check uv
Write-Host "[1/4] Checking uv environment..." -ForegroundColor Yellow
try {
    $null = uv --version
    Write-Host "      uv environment ready" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] uv not found. Please install: pip install uv" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Step 2: Sync dependencies
Write-Host "[2/4] Syncing dependencies (uv sync)..." -ForegroundColor Yellow
try {
    uv sync
    if ($LASTEXITCODE -ne 0) { throw "uv sync failed" }
    Write-Host "      Dependencies synced" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Dependency sync failed: $_" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Step 3: Run analysis
Write-Host "[3/4] Running data analysis..." -ForegroundColor Yellow
try {
    uv run python analysis.py
    if ($LASTEXITCODE -ne 0) { throw "analysis failed" }
    Write-Host "      13 charts generated" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Analysis failed: $_" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Step 4: Generate Word documents
Write-Host "[4/4] Generating Word documents..." -ForegroundColor Yellow

Write-Host "      - Generating resume..."
try {
    uv run python generate_resume_docx.py
    $resumePath = Join-Path $ResumeDir "resume.docx"
    Write-Host "        -> $resumePath" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Resume generation failed" -ForegroundColor DarkYellow
}

Write-Host "      - Generating report..."
try {
    uv run python generate_report_docx.py
    $reportPath = Join-Path $ProjectDir "analysis_report.docx"
    Write-Host "        -> $reportPath" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Report generation failed" -ForegroundColor DarkYellow
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   All done!" -ForegroundColor Green
Write-Host ""
Write-Host "   Output files:" -ForegroundColor White
Write-Host "     $ProjectDir\image\         (13 charts)" -ForegroundColor Gray
Write-Host "     $ResumeDir\resume.docx     (resume)" -ForegroundColor Gray
Write-Host "     $ProjectDir\analysis_report.docx (report)" -ForegroundColor Gray
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

Read-Host "Press Enter to exit"
