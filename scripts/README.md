# 腳本說明

## 📜 可用腳本

### deploy_qwen3_agent.ps1
**主要部署腳本**

從專案根目錄執行：
```powershell
.\scripts\deploy_qwen3_agent.ps1
```

功能：
- 檢查必要文件
- 檢查配置（Ollama URL）
- 設置虛擬環境
- 安裝依賴
- 檢查 GCP 認證
- 部署到 Agent Engine

### get_ngrok_url.ps1
**獲取 ngrok 公開 URL**

從專案根目錄執行：
```powershell
.\scripts\get_ngrok_url.ps1
```

功能：
- 連接 ngrok API
- 獲取當前公開 URL
- 測試連接
- 顯示配置建議

### delete_qwen3_agents.ps1
**刪除 Agent Engine 實例**

從專案根目錄執行：
```powershell
.\scripts\delete_qwen3_agents.ps1
```

功能：
- 查找所有包含 "Qwen3" 的 Agent Engine
- 列出找到的 Agent Engine
- 逐一刪除（需要確認）

## 💡 使用提示

所有腳本都應該從**專案根目錄**執行，而不是在 scripts 資料夾內執行。

