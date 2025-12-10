# 獲取當前 ngrok 公開 URL
# 使用方式：從專案根目錄執行 .\scripts\get_ngrok_url.ps1

Write-Host "獲取 ngrok 公開 URL..." -ForegroundColor Cyan
Write-Host ""

try {
    $tunnels = Invoke-RestMethod -Uri "http://localhost:4040/api/tunnels" -Method Get -ErrorAction Stop
    
    if ($tunnels.tunnels -and $tunnels.tunnels.Count -gt 0) {
        $tunnel = $tunnels.tunnels[0]
        $publicUrl = $tunnel.public_url
        
        Write-Host "✅ ngrok 正在運行" -ForegroundColor Green
        Write-Host ""
        Write-Host "公開 URL: $publicUrl" -ForegroundColor Cyan
        Write-Host "本地地址: $($tunnel.config.addr)" -ForegroundColor White
        Write-Host ""
        Write-Host "複製此 URL 到 config.py 或環境變數：" -ForegroundColor Yellow
        Write-Host "  LOCAL_OLLAMA_URL = `"$publicUrl`"" -ForegroundColor White
        Write-Host ""
        
        # 測試連接
        Write-Host "測試連接..." -ForegroundColor Yellow
        try {
            $testUrl = $publicUrl -replace "https://", "https://" -replace "http://", "http://"
            $testUrl = $testUrl.TrimEnd('/') + "/api/tags"
            $response = Invoke-WebRequest -Uri $testUrl -UseBasicParsing -TimeoutSec 5
            if ($response.StatusCode -eq 200) {
                Write-Host "✅ 連接測試成功！" -ForegroundColor Green
            } else {
                Write-Host "⚠️  連接測試返回狀態碼: $($response.StatusCode)" -ForegroundColor Yellow
            }
        } catch {
            Write-Host "⚠️  連接測試失敗: $($_.Exception.Message)" -ForegroundColor Yellow
            Write-Host "   這可能是正常的，因為 ngrok 可能需要一些時間來建立連接" -ForegroundColor Cyan
        }
    } else {
        Write-Host "❌ 沒有找到活躍的 ngrok 隧道" -ForegroundColor Red
        Write-Host "請先執行: .\setup_ngrok.ps1" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ 無法連接到 ngrok API (http://localhost:4040)" -ForegroundColor Red
    Write-Host "錯誤: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "請確認：" -ForegroundColor Yellow
    Write-Host "  1. ngrok 正在運行" -ForegroundColor White
    Write-Host "  2. 訪問 http://localhost:4040 查看 ngrok 控制台" -ForegroundColor White
}
