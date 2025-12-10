# Qwen3 Agent - Google Agent Engine 部署專案

## 📋 專案簡介

這是一個將本地 Qwen3 模型（透過 Ollama）部署到 Google Agent Engine 的專案。使用 ngrok 將本地 Ollama 服務暴露給 GCP 訪問。

## 🏗️ 專案結構

```
.
├── qwen3_agent/          # Qwen3 Agent 核心代碼
│   ├── agent.py          # Agent 主要邏輯
│   ├── config.py         # 配置文件（含強化 INSTRUCTION）
│   └── requirements.txt
│
├── docs/                 # 文檔
│   ├── COMPLETE_GUIDE.md ⭐ 完整教戰手冊
│   ├── ARCHITECTURE_DIAGRAMS.md  # 架構圖
│   └── ...其他文檔
│
├── scripts/              # 部署和工具腳本
│   ├── deploy_qwen3_agent.ps1
│   └── get_ngrok_url.ps1
│
├── tests/                # 測試工具
│   └── test_*.py
│
├── tools/                # 監控工具
│   └── monitor_*.py
│
├── ngrok.exe             # ngrok 工具
├── requirements.txt      # 項目依賴
└── archive/              # 封存的舊文件
```

## 🚀 快速開始

### 1. 設置 ngrok

```powershell
# 啟動 ngrok
Start-Process -FilePath ".\ngrok.exe" -ArgumentList "http","11434" -WindowStyle Minimized

# 獲取 ngrok URL
.\scripts\get_ngrok_url.ps1
```

### 2. 更新配置

編輯 `qwen3_agent/config.py`，更新 `LOCAL_OLLAMA_URL` 為 ngrok URL。

### 3. 部署

```powershell
.\scripts\deploy_qwen3_agent.ps1
```

## 📚 詳細文檔

**完整操作手冊**: 請查看 `docs/COMPLETE_GUIDE.md`

**所有文檔**: 請查看 `docs/` 資料夾

## 📊 工具和測試

- **測試工具**: `tests/` 資料夾
- **監控工具**: `tools/` 資料夾
- **部署腳本**: `scripts/` 資料夾

## 🔗 相關連結

- **GCP Console**: https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project=gen-lang-client-0927009312
- **ngrok 控制台**: http://localhost:4040
- **Mermaid Live Editor**: https://mermaid.live/ (查看架構圖)

## ⚠️ 注意事項

1. 保持 ngrok 運行：必須保持 ngrok 進程運行
2. ngrok URL 會改變：每次重啟需要更新配置並重新部署
3. 詳細說明請參考 `docs/COMPLETE_GUIDE.md`
