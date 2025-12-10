# 監控工具使用指南

## 概述

提供了三個監控工具來查看地端模型和 GCP Agent Engine 的使用情況：

1. **本地 Ollama 監控** - 查看本地 Ollama 服務的調用情況
2. **GCP Agent Engine 監控** - 查看 GCP 部署的 Agent 調用情況
3. **完整儀表板** - 同時顯示兩個服務的監控信息

## 工具說明

### 1. 本地 Ollama 監控

查看本地 Ollama 服務的使用情況：

```bash
python monitor_ollama_usage.py
```

**功能：**
- ✅ 顯示 Ollama 服務版本
- ✅ 列出所有可用模型及其大小
- ✅ 顯示當前運行中的調用進程
- ✅ 顯示模型修改時間

**輸出示例：**
```
📊 服務信息
  版本: 0.13.2

📦 可用模型
  • qwen3:1.7b
    大小: 1.27 GB
    
🔄 當前運行中的調用
  目前沒有運行中的調用
```

### 2. GCP Agent Engine 監控

查看部署在 GCP 的 Agent Engine 調用情況：

```bash
python monitor_gcp_agent_engine.py
```

**選項：**
```bash
# 查看過去 60 分鐘的日誌（預設）
python monitor_gcp_agent_engine.py

# 查看過去 120 分鐘的日誌
python monitor_gcp_agent_engine.py --minutes 120

# 指定不同的 Agent ID
python monitor_gcp_agent_engine.py --agent-id YOUR_AGENT_ID
```

**功能：**
- ✅ 顯示 Agent 基本信息（名稱、描述、狀態）
- ✅ 查詢最近的調用日誌
- ✅ 顯示調用時間和詳細信息
- ✅ 過濾和顯示錯誤日誌

**前提條件：**
- 需要安裝 `gcloud` CLI
- 需要登入並有適當的權限：`gcloud auth login`
- 需要啟用 Application Default Credentials：`gcloud auth application-default login`

### 3. 完整儀表板

同時查看本地 Ollama 和 GCP Agent Engine 的使用情況：

```bash
python monitor_all.py
```

**選項：**
```bash
# 查看過去 60 分鐘的 GCP 日誌（預設）
python monitor_all.py

# 查看過去 120 分鐘的 GCP 日誌
python monitor_all.py --minutes 120
```

## 詳細使用說明

### 查看 Ollama 日誌

Ollama 的詳細調用日誌通常在服務器的標準輸出中。如果您是通過服務運行的，可以：

1. **查看 Windows 服務日誌**（如果 Ollama 作為服務運行）
2. **查看啟動 Ollama 的控制台輸出**
3. **使用 Ollama 的 API 端點**：
   ```bash
   # 獲取當前運行進程
   curl http://localhost:11434/api/ps
   
   # 獲取模型列表
   curl http://localhost:11434/api/tags
   ```

### 查看 GCP 日誌（詳細）

如果需要查看更詳細的 GCP 日誌，可以：

1. **在 GCP Console 查看**：
   - https://console.cloud.google.com/logs/query?project=gen-lang-client-0927009312

2. **使用 gcloud CLI**：
   ```bash
   gcloud logging read \
     'resource.type="aiplatform.googleapis.com/ReasoningEngine"' \
     --project=gen-lang-client-0927009312 \
     --limit=50
   ```

3. **查看 Agent Engine 詳情**：
   - https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project=gen-lang-client-0927009312

## 快速查詢命令

### 查看本地 Ollama 當前狀態
```bash
python monitor_ollama_usage.py
```

### 查看 GCP Agent 最近調用
```bash
python monitor_gcp_agent_engine.py --minutes 30
```

### 完整監控儀表板
```bash
python monitor_all.py --minutes 60
```

### 直接查詢 Ollama API
```bash
# 檢查 Ollama 是否運行
curl http://localhost:11434/api/tags

# 或使用 Tailscale IP
curl http://100.83.255.10:11434/api/tags

# 查看當前運行進程
curl http://localhost:11434/api/ps
```

## 常見問題

### Q: GCP 監控工具顯示 "無法查詢日誌"

**A:** 請確認：
1. 已安裝 gcloud CLI
2. 已執行 `gcloud auth login`
3. 已執行 `gcloud auth application-default login`
4. 有適當的權限查看日誌

### Q: 如何查看更詳細的調用信息？

**A:** 
- Ollama: 查看服務器控制台輸出或日誌文件
- GCP: 使用 GCP Console 的日誌查看器，可以設置更詳細的過濾條件

### Q: 可以實時監控嗎？

**A:** 目前工具是手動查詢。如果需要實時監控，可以：
1. 定期執行監控腳本（例如每分鐘）
2. 使用 GCP Console 的日誌流功能
3. 設置告警通知

## 後續擴展

可以考慮添加：
- 🔔 實時日誌流監控
- 📊 統計圖表（調用次數、響應時間等）
- 🚨 告警通知（錯誤、異常調用等）
- 📈 使用量趨勢分析

