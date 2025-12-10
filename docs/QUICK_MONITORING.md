# 快速監控指南

## 快速查看調用情況

### 1. 本地 Ollama 監控（最簡單）

```bash
python monitor_ollama_usage.py
```

這會顯示：
- ✅ Ollama 版本
- ✅ 可用模型列表
- ✅ 當前運行中的調用

### 2. 完整監控儀表板

```bash
python monitor_all.py
```

同時顯示本地和 GCP 的使用情況。

### 3. 直接查詢 Ollama API

**查看可用模型：**
```bash
curl http://100.83.255.10:11434/api/tags
```

**查看當前運行進程：**
```bash
curl http://100.83.255.10:11434/api/ps
```

**查看 Ollama 版本：**
```bash
curl http://100.83.255.10:11434/api/version
```

### 4. GCP Console 查看

**Agent Engine 詳情：**
https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project=gen-lang-client-0927009312

**日誌查看器：**
https://console.cloud.google.com/logs/query?project=gen-lang-client-0927009312

## 常用監控場景

### 場景 1: 檢查是否有用戶正在調用
```bash
python monitor_ollama_usage.py
```
查看 "🔄 當前運行中的調用" 部分

### 場景 2: 查看 GCP 用戶的調用記錄
```bash
python monitor_gcp_agent_engine.py --minutes 60
```

### 場景 3: 完整監控（本地 + 雲端）
```bash
python monitor_all.py --minutes 60
```

