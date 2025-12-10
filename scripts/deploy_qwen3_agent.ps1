# 部署 qwen3_agent 到 GCP Agent Engine
# 這個腳本會將配置好的 qwen3_agent 部署到 GCP

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "部署 Qwen3 Agent 到 GCP Agent Engine" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 檢查必要檔案
# 注意：從 scripts/ 資料夾執行時，路徑需要調整
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir

$requiredFiles = @(
    "$projectRoot\qwen3_agent\agent.py",
    "$projectRoot\qwen3_agent\config.py",
    "$projectRoot\qwen3_agent\__init__.py",
    "$projectRoot\requirements.txt"
)

foreach ($file in $requiredFiles) {
    if (-not (Test-Path $file)) {
        Write-Host "[ERROR] 找不到必要檔案: $file" -ForegroundColor Red
        exit 1
    }
}
Write-Host "[OK] 所有必要檔案都存在" -ForegroundColor Green
Write-Host ""

# 切換到專案根目錄
Set-Location $projectRoot

# 檢查配置
Write-Host "檢查配置..." -ForegroundColor Yellow
$configContent = Get-Content "qwen3_agent\config.py" -Raw -Encoding UTF8
$urlPattern = 'LOCAL_OLLAMA_URL\s*=\s*os\.getenv\([^,]+,\s*"([^"]+)"'
$urlMatch = [regex]::Match($configContent, $urlPattern)
if ($urlMatch.Success) {
    $ollamaUrl = $urlMatch.Groups[1].Value
    Write-Host "  Ollama URL: $ollamaUrl" -ForegroundColor Cyan
    
    if ($ollamaUrl -eq "http://localhost:11434") {
        Write-Host "  [WARNING] LOCAL_OLLAMA_URL 設定為 localhost" -ForegroundColor Yellow
        Write-Host "  這在 GCP Agent Engine 中無法使用，請設定為可從外部訪問的 URL" -ForegroundColor Yellow
        Write-Host "  選項:" -ForegroundColor White
        Write-Host "    1. 使用 ngrok: .\ngrok.exe http 11434" -ForegroundColor White
        Write-Host "    2. 使用 VPN: 設定 VPN IP" -ForegroundColor White
        Write-Host ""
        $continue = Read-Host "是否繼續部署？(y/N)"
        if ($continue -ne "y" -and $continue -ne "Y") {
            Write-Host "部署已取消" -ForegroundColor Yellow
            exit 0
        }
    }
} else {
    Write-Host "  [WARNING] 無法讀取 LOCAL_OLLAMA_URL" -ForegroundColor Yellow
}
Write-Host ""

# 檢查 Python 3.13 虛擬環境
Write-Host "檢查 Python 3.13 虛擬環境..." -ForegroundColor Yellow
$venvPath = "$projectRoot\.venv313"
$venvActivate = "$venvPath\Scripts\Activate.ps1"

if (-not (Test-Path $venvActivate)) {
    Write-Host "建立 Python 3.13 虛擬環境..." -ForegroundColor Yellow
    $test = & py -3.13 --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] 未找到 Python 3.13" -ForegroundColor Red
        Write-Host "請安裝 Python 3.13: winget install Python.Python.3.13" -ForegroundColor Yellow
        exit 1
    }
    
    & py -3.13 -m venv $venvPath
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] 虛擬環境建立失敗" -ForegroundColor Red
        exit 1
    }
    Write-Host "[OK] 虛擬環境建立成功" -ForegroundColor Green
}

# 啟用虛擬環境
Write-Host "啟用虛擬環境..." -ForegroundColor Yellow
& $venvActivate
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] 無法啟用虛擬環境" -ForegroundColor Red
    exit 1
}

# 安裝依賴
Write-Host "安裝依賴..." -ForegroundColor Yellow
& python -m pip install --upgrade pip --quiet
& python -m pip install -r "$projectRoot\requirements.txt" --quiet
& python -m pip install 'google-cloud-aiplatform[agent_engines,adk]>=1.112.0' --quiet
& python -m pip install 'google-adk[cli]' --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] 依賴安裝失敗" -ForegroundColor Red
    exit 1
}
Write-Host "[OK] 依賴安裝完成" -ForegroundColor Green
Write-Host ""

# 檢查 Google Cloud 認證
Write-Host "檢查 Google Cloud 認證..." -ForegroundColor Yellow
$gcloudAuth = gcloud auth application-default print-access-token 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARNING] 未找到 Google Cloud 認證" -ForegroundColor Yellow
    Write-Host "請先執行: gcloud auth application-default login" -ForegroundColor Yellow
    Write-Host ""
    $continue = Read-Host "是否現在進行認證？(y/N)"
    if ($continue -eq "y" -or $continue -eq "Y") {
        gcloud auth application-default login
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[ERROR] 認證失敗" -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "部署已取消" -ForegroundColor Yellow
        exit 0
    }
}
Write-Host "[OK] Google Cloud 認證正常" -ForegroundColor Green
Write-Host ""

# 設定環境變數
$env:GOOGLE_CLOUD_PROJECT = "gen-lang-client-0927009312"
$env:GOOGLE_CLOUD_REGION = "us-central1"

Write-Host "環境變數已設定：" -ForegroundColor Cyan
Write-Host "  GOOGLE_CLOUD_PROJECT: $env:GOOGLE_CLOUD_PROJECT" -ForegroundColor White
Write-Host "  GOOGLE_CLOUD_REGION: $env:GOOGLE_CLOUD_REGION" -ForegroundColor White
Write-Host ""

# 執行部署
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "開始部署到 Agent Engine..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "這可能需要幾分鐘時間..." -ForegroundColor Yellow
Write-Host ""

$deployArgs = @(
    "deploy", "agent_engine",
    "--project=gen-lang-client-0927009312",
    "--region=us-central1",
    '--display_name="Qwen3 Local Model Agent"',
    '--description="通用型智慧助理，提供系統性、結構化的準確回答"',
    "qwen3_agent"
)

Write-Host "執行部署指令：adk $($deployArgs -join ' ')" -ForegroundColor Yellow
Write-Host ""

& adk @deployArgs

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "部署成功！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "您可以在 GCP Console 中查看：" -ForegroundColor Cyan
    Write-Host "  https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project=gen-lang-client-0927009312" -ForegroundColor White
    Write-Host ""
    Write-Host "測試 Agent：" -ForegroundColor Cyan
    Write-Host "  1. 在 GCP Console 中開啟 Agent Engine" -ForegroundColor White
    Write-Host "  2. 選擇部署的 Agent" -ForegroundColor White
    Write-Host "  3. 使用測試介面進行對話" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "部署失敗" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "請檢查：" -ForegroundColor Yellow
    Write-Host "  1. Google Cloud 認證是否正確" -ForegroundColor White
    Write-Host "  2. 是否已啟用 Vertex AI API" -ForegroundColor White
    Write-Host "  3. 是否有足夠的權限" -ForegroundColor White
    Write-Host "  4. LOCAL_OLLAMA_URL 是否可從 GCP 訪問" -ForegroundColor White
    Write-Host ""
}
