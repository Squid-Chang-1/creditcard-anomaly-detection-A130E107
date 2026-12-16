<#
.SYNOPSIS
    學校電腦／新環境一鍵重建腳本（Windows PowerShell 5.1+）
.DESCRIPTION
    自動檢查並安裝缺少的開發工具（VS Code、Node.js LTS、GitHub CLI、Codex CLI），
    建立 Python .venv 虛擬環境並安裝套件，同時自動偵測 Downloads 中的 creditcard.csv。
.EXAMPLE
    .\setup.ps1                # 預設：檢查工具 + 安裝輕量極速版 Python 套件
    .\setup.ps1 -Full          # 安裝完整版套件（含 PyTorch、Jupyter、python-pptx）
    .\setup.ps1 -SkipTools     # 跳過 winget/npm 工具安裝，只建置 Python 環境
    .\setup.ps1 -LoginGitHub   # 結束後順便啟動 gh auth login 登入 GitHub
#>
param(
    [switch]$Full,
    [switch]$SkipTools,
    [switch]$LoginGitHub
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

function Refresh-SessionPath {
    $machinePath = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
    $userPath = [System.Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$machinePath;$userPath"
}

Refresh-SessionPath

function Install-WingetPackageIfMissing {
    param(
        [string]$CommandName,
        [string]$WingetId,
        [string]$DisplayName,
        [string]$FallbackPath = "",
        [switch]$UserScope
    )
    $hasFallback = ($FallbackPath -ne "") -and (Test-Path $FallbackPath)
    if ((Get-Command $CommandName -ErrorAction SilentlyContinue) -or $hasFallback) {
        Write-Host "[OK] 已安裝 $DisplayName ($CommandName)" -ForegroundColor Green
        return
    }
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Write-Host "[WARN] 找不到 winget，請手動安裝 $DisplayName ($WingetId)" -ForegroundColor Yellow
        return
    }
    Write-Host "[INFO] 正在透過 winget 安裝 $DisplayName ..." -ForegroundColor Cyan
    $argsList = @(
        "install", "--id", $WingetId, "--exact", "--source", "winget",
        "--silent", "--accept-package-agreements", "--accept-source-agreements"
    )
    if ($UserScope) {
        $argsList += @("--scope", "user")
    }
    & winget @argsList
    if ($LASTEXITCODE -eq -1978335189) {
        Write-Host "[OK] $DisplayName 已是最新版本" -ForegroundColor Green
    } elseif ($LASTEXITCODE -ne 0) {
        Write-Host "[WARN] $DisplayName 安裝回傳代碼 $LASTEXITCODE，請檢查權限或網路。" -ForegroundColor Yellow
    }
    Refresh-SessionPath
}

Write-Host "=== 1. 檢查基礎開發工具 ===" -ForegroundColor Cyan
if (-not $SkipTools) {
    Install-WingetPackageIfMissing -CommandName "git" -WingetId "Git.Git" -DisplayName "Git"
    Install-WingetPackageIfMissing -CommandName "python" -WingetId "Python.Python.3.10" -DisplayName "Python 3.10"
    Install-WingetPackageIfMissing -CommandName "code" -WingetId "Microsoft.VisualStudioCode" -DisplayName "VS Code" -FallbackPath "$env:LOCALAPPDATA\Programs\Microsoft VS Code\Code.exe" -UserScope
    Install-WingetPackageIfMissing -CommandName "node" -WingetId "OpenJS.NodeJS.LTS" -DisplayName "Node.js LTS"
    Install-WingetPackageIfMissing -CommandName "gh" -WingetId "GitHub.cli" -DisplayName "GitHub CLI"

    if (Get-Command "codex" -ErrorAction SilentlyContinue) {
        Write-Host "[OK] 已安裝 OpenAI Codex CLI (codex)" -ForegroundColor Green
    } elseif (Get-Command "npm" -ErrorAction SilentlyContinue) {
        Write-Host "[INFO] 正在安裝 OpenAI Codex CLI (@openai/codex) ..." -ForegroundColor Cyan
        npm install -g @openai/codex
        Refresh-SessionPath
    } else {
        Write-Host "[WARN] 尚未偵測到 npm，略過 @openai/codex 安裝。" -ForegroundColor Yellow
    }
} else {
    Write-Host "[SKIP] 已略過開發工具安裝 (-SkipTools)" -ForegroundColor Yellow
}

Write-Host "`n=== 2. 建立 Python 虛擬環境與安裝套件 ===" -ForegroundColor Cyan
if (-not (Get-Command "python" -ErrorAction SilentlyContinue)) {
    throw "找不到 python 指令，請先安裝 Python 3.10+ 後再重新執行本腳本。"
}

$VenvDir = Join-Path $ProjectRoot ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "[INFO] 正在建立虛擬環境 .venv ..." -ForegroundColor Cyan
    python -m venv $VenvDir
} else {
    Write-Host "[OK] 虛擬環境 .venv 已存在" -ForegroundColor Green
}

& $VenvPython -m pip install --upgrade pip

$ReqFile = if ($Full) { "requirements.txt" } else { "requirements-fast.txt" }
$ReqPath = Join-Path $ProjectRoot $ReqFile
Write-Host "[INFO] 正在安裝套件清單: $ReqFile ..." -ForegroundColor Cyan
& $VenvPython -m pip install -r $ReqPath

Write-Host "`n=== 3. 檢查資料集 data\creditcard.csv ===" -ForegroundColor Cyan
$DataDir = Join-Path $ProjectRoot "data"
$TargetCsv = Join-Path $DataDir "creditcard.csv"
$DownloadsCsv = Join-Path $env:USERPROFILE "Downloads\creditcard.csv"

if (Test-Path $TargetCsv) {
    Write-Host "[OK] 資料集已就位: $TargetCsv" -ForegroundColor Green
} elseif (Test-Path $DownloadsCsv) {
    New-Item -ItemType Directory -Path $DataDir -Force | Out-Null
    Copy-Item $DownloadsCsv $TargetCsv -Force
    Write-Host "[OK] 已自動從 Downloads 複製到: $TargetCsv" -ForegroundColor Green
} else {
    Write-Host "[WARN] 找不到 creditcard.csv！請將資料集放到 $TargetCsv" -ForegroundColor Yellow
}

Write-Host "`n=== 4. Git / GitHub 快速設定 ===" -ForegroundColor Cyan
if ($LoginGitHub -and (Get-Command "gh" -ErrorAction SilentlyContinue)) {
    gh auth login -h github.com -p https --web --skip-ssh-key
    gh auth setup-git
} else {
    Write-Host "[INFO] 若要連線 GitHub，請執行: gh auth login -h github.com -p https --web --skip-ssh-key" -ForegroundColor Gray
    Write-Host "[INFO] 並設定 Git 身分: git config --global user.name `"Squid-Chang-1`"" -ForegroundColor Gray
    Write-Host "                         git config --global user.email `"wen870814@gmail.com`"" -ForegroundColor Gray
}

Write-Host "`n[DONE] 環境建置完成！可執行以下指令開始測試:" -ForegroundColor Green
Write-Host "  .\.venv\Scripts\python.exe models\09_xgboost.py" -ForegroundColor White
Write-Host "  .\.venv\Scripts\python.exe run_all.py" -ForegroundColor White
