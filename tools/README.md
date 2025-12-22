# 監控工具說明

## 📊 監控工具列表

### monitor_all.py
**完整監控儀表板（推薦）**

```powershell
python tools\monitor_all.py
```

同時顯示本地 Ollama 和 GCP Agent Engine 的使用情況。

### monitor_ollama_usage.py
**本地 Ollama 監控**

```powershell
python tools\monitor_ollama_usage.py
```

顯示：
- Ollama 版本
- 可用模型列表
- 當前運行中的調用

### monitor_gcp_agent_engine.py
**GCP Agent Engine 監控**

```powershell
python tools\monitor_gcp_agent_engine.py --minutes 60
```

顯示：
- Agent 基本信息
- 最近的調用日誌
- 錯誤和警告

## 📋 使用建議

**日常監控**:
```powershell
python tools\monitor_all.py
```

**查看特定時段的日誌**:
```powershell
python tools\monitor_gcp_agent_engine.py --minutes 120
```

## 🔗 相關文檔

詳細使用說明請參考 `docs/COMPLETE_GUIDE.md` 中的「監控與維護」章節

