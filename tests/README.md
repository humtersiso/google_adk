# 測試工具說明

## 🧪 測試工具列表

### test_qwen3_simple.py
**簡單單次測試**

```powershell
python tests\test_qwen3_simple.py
```

快速測試 Agent 是否正常工作。

### test_qwen3_local.py
**本地完整測試**

```powershell
python tests\test_qwen3_local.py
```

測試本地環境下的 Agent 功能。

### test_qwen3_cloud_simulation.py
**模擬雲端測試**

```powershell
python tests\test_qwen3_cloud_simulation.py
```

模擬從 GCP 環境呼叫本地 Ollama 服務。

### test_qwen3_setup.py
**配置測試**

```powershell
python tests\test_qwen3_setup.py
```

檢查 Agent 配置是否正確。

### test_ngrok_connection.py
**ngrok 連接測試**

```powershell
python tests\test_ngrok_connection.py
```

測試 ngrok URL 是否可以正常訪問 Ollama。

## 📋 使用建議

部署前建議執行：
1. `test_qwen3_setup.py` - 確認配置
2. `test_ngrok_connection.py` - 確認 ngrok 連接
3. `test_qwen3_simple.py` - 快速功能測試

部署後建議執行：
- `test_qwen3_cloud_simulation.py` - 模擬雲端環境測試

