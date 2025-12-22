# 刪除所有 Qwen3 Agent Engine 的 PowerShell 腳本

$project = "gen-lang-client-0927009312"
$location = "us-central1"

Write-Host "正在查找和刪除 Qwen3 Agent Engine..." -ForegroundColor Cyan
Write-Host "Project: $project" -ForegroundColor White
Write-Host "Location: $location" -ForegroundColor White
Write-Host ""

# 獲取 access token
Write-Host "獲取認證 token..." -ForegroundColor Yellow
try {
    $token = gcloud auth print-access-token 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ 認證失敗，請先執行: gcloud auth login" -ForegroundColor Red
        exit 1
    }
    $token = $token.ToString().Trim()
    Write-Host "✅ Token 獲取成功" -ForegroundColor Green
} catch {
    Write-Host "❌ 獲取 token 失敗: $_" -ForegroundColor Red
    exit 1
}

# 列出所有 reasoning engines
Write-Host "`n正在列出所有 Reasoning Engines..." -ForegroundColor Yellow
$url = "https://discoveryengine.googleapis.com/v1alpha/projects/$project/locations/$location/reasoningEngines"
$headers = @{
    "Authorization" = "Bearer $token"
    "Content-Type" = "application/json"
}

try {
    $response = Invoke-RestMethod -Uri $url -Method Get -Headers $headers
    $engines = $response.reasoningEngines
    
    if (-not $engines -or $engines.Count -eq 0) {
        Write-Host "沒有找到任何 Reasoning Engine" -ForegroundColor Yellow
        exit 0
    }
    
    Write-Host "`n找到 $($engines.Count) 個 Reasoning Engine：" -ForegroundColor Cyan
    Write-Host ("=" * 60) -ForegroundColor Gray
    
    $qwen3Engines = @()
    foreach ($engine in $engines) {
        $engineId = $engine.name.Split('/')[-1]
        $displayName = if ($engine.displayName) { $engine.displayName } else { "N/A" }
        
        Write-Host "ID: $engineId" -ForegroundColor White
        Write-Host "名稱: $displayName" -ForegroundColor White
        Write-Host "完整路徑: $($engine.name)" -ForegroundColor Gray
        Write-Host ("-" * 60) -ForegroundColor Gray
        
        # 檢查是否包含 "Qwen3" 或 "qwen3"
        if ($displayName -match "qwen3|Qwen3|qwen|Qwen" -or $engine.name -match "qwen3|Qwen3") {
            $qwen3Engines += $engine
        }
    }
    
    if ($qwen3Engines.Count -eq 0) {
        Write-Host "`n沒有找到包含 'Qwen3' 的 Reasoning Engine" -ForegroundColor Yellow
        exit 0
    }
    
    Write-Host "`n找到 $($qwen3Engines.Count) 個包含 'Qwen3' 的 Reasoning Engine" -ForegroundColor Cyan
    Write-Host "`n開始刪除..." -ForegroundColor Yellow
    
    foreach ($engine in $qwen3Engines) {
        $engineId = $engine.name.Split('/')[-1]
        $displayName = if ($engine.displayName) { $engine.displayName } else { "N/A" }
        
        Write-Host "`n正在刪除: $displayName (ID: $engineId)..." -ForegroundColor Yellow
        
        try {
            $deleteUrl = "https://discoveryengine.googleapis.com/v1alpha/$($engine.name)"
            $deleteResponse = Invoke-WebRequest -Uri $deleteUrl -Method Delete -Headers $headers -UseBasicParsing
            
            if ($deleteResponse.StatusCode -in @(200, 204)) {
                Write-Host "✅ 成功刪除: $displayName" -ForegroundColor Green
            } else {
                Write-Host "⚠️  刪除回應狀態碼: $($deleteResponse.StatusCode)" -ForegroundColor Yellow
            }
        } catch {
            if ($_.Exception.Response.StatusCode -eq 404) {
                Write-Host "⚠️  Agent Engine 不存在或已被刪除: $displayName" -ForegroundColor Yellow
            } else {
                Write-Host "❌ 刪除失敗: $displayName" -ForegroundColor Red
                Write-Host "   錯誤: $($_.Exception.Message)" -ForegroundColor Red
            }
        }
    }
    
    Write-Host "`n" + ("=" * 60) -ForegroundColor Gray
    Write-Host "刪除操作完成！" -ForegroundColor Green
    
} catch {
    Write-Host "❌ 發生錯誤: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "回應內容: $responseBody" -ForegroundColor Red
    }
    exit 1
}

