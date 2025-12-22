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

### 其他測試工具

- **`test_filter_thinking.py`** - 測試思考過程過濾功能
- **`test_filter_comparison.py`** - 比較不同過濾方法的效果
- **`test_json_vs_filter.py`** - 比較 JSON Structured Outputs 與過濾方式
- **`test_ollama_think_tags.py`** - 測試 Ollama 思考標籤格式
- **`test_raw_response.py`** - 測試原始回應格式
- **`test_structured_output.py`** - 測試結構化輸出功能
- **`generate_html_table.py`** - 生成測試結果的 HTML 表格

## 📋 使用建議

部署前建議執行：
1. `test_qwen3_setup.py` - 確認配置
2. `test_ngrok_connection.py` - 確認 ngrok 連接
3. `test_qwen3_simple.py` - 快速功能測試

部署後建議執行：
- `test_qwen3_cloud_simulation.py` - 模擬雲端環境測試

## 🔗 相關文檔

詳細測試說明請參考 `docs/COMPLETE_GUIDE.md` 中的「測試驗證」章節

