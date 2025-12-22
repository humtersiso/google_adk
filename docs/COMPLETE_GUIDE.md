# Qwen3 Agent 完整部署教戰手冊

## 📋 目錄

1. [專案說明](#專案說明)
2. [使用的技術和工具](#使用的技術和工具)
3. [系統架構](#系統架構)
4. [前置準備](#前置準備)
5. [環境設置](#環境設置)
6. [ngrok 設置](#ngrok-設置)
7. [Agent 配置](#agent-配置)
8. [部署到 GCP](#部署到-gcp)
9. [測試驗證](#測試驗證)
10. [監控與維護](#監控與維護)
11. [故障排除](#故障排除)

---

## 📖 專案說明

### 專案目標

將本地運行的 Qwen3 模型（透過 Ollama）部署到 Google Agent Engine，讓 GCP 用戶可以透過 Agent Engine 調用您筆電上的本地模型。

### 核心概念

1. **本地模型服務**: 在筆電上運行 Ollama，提供 Qwen3:1.7b 模型服務
2. **網路穿透**: 使用 ngrok 將本地服務暴露到互聯網
3. **雲端 Agent**: 在 GCP Agent Engine 上部署 Agent，透過 LiteLLM 連接本地模型
4. **統一介面**: 用戶透過 GCP Console 使用，無需知道背後是本地模型

### 專案優勢

- ✅ **成本節省**: 不需要 GCP 的 GPU 資源，使用本地硬體
- ✅ **資料隱私**: 模型和數據都在本地，不經過第三方雲端
- ✅ **靈活控制**: 可以隨時更換本地模型，不受 GCP 限制
- ✅ **離線能力**: 本地模型可以離線運行（ngrok 需要網路）

### 技術架構說明

**為什麼需要 ngrok？**
- GCP Agent Engine 在雲端運行，無法直接訪問本地 localhost
- ngrok 創建一個隧道，將雲端請求轉發到本地服務
- 免費版適合開發測試，生產環境建議使用固定 IP 或 VPN

**ngrok 安全性說明：**
- ⚠️ **公開 URL 風險**: ngrok 免費版產生的 URL 是公開的，任何人都知道這個網址
- 🔒 **基本防護**: ngrok 本身會加密傳輸（HTTPS），但 URL 本身沒有身份驗證
- 🛡️ **可用的安全措施**:
  - **ngrok Authtoken**: 使用帳號登入，可以追蹤和限制訪問
  - **ngrok 付費版**: 支援 IP 白名單、密碼保護、域名綁定等功能
  - **Ollama 層級防護**: 可以設置 Ollama 只接受特定來源的請求（需要額外配置）
  - **防火牆規則**: 在本機設置防火牆規則限制訪問
- 📌 **建議**: 開發測試用免費版即可，生產環境建議升級付費版或使用 VPN（如 Tailscale）

**為什麼使用 LiteLLM？**
- LiteLLM 提供統一的模型接口，支援多種模型後端
- ADK 原生支援 LiteLLM，可以輕鬆連接不同模型服務
- 使用 `ollama_chat` provider 確保正確的工具調用行為

**為什麼使用 Agent Engine？**
- Google Agent Engine 提供完整的 Agent 運行環境
- 支援會話管理、工具調用、錯誤處理等完整功能
- 可以透過 GCP Console 直接測試和使用

---

## 🛠️ 使用的技術和工具

### 核心技術棧

| 技術/工具 | 版本/說明 | 用途 |
|----------|----------|------|
| **Ollama** | 最新版 | 本地模型運行環境，提供 Qwen3:1.7b 模型 |
| **Qwen3:1.7b** | 1.7B 參數 | 實際運行的語言模型 |
| **ngrok** | 最新版 | 網路隧道工具，將本地服務暴露到互聯網 |
| **Google Agent Engine** | ADK v0.1.0+ | GCP 的 Agent 運行平台 |
| **LiteLLM** | v1.65.5+ | 統一模型接口，連接 Ollama 和 Agent Engine |
| **Python** | 3.13 | 開發和運行環境 |
| **Google ADK** | 最新版 | Agent 開發框架 |

### 專案工具列表

#### 部署工具
- **`scripts/deploy_qwen3_agent.ps1`**
  - 自動化部署腳本
  - 檢查環境、安裝依賴、執行部署
  - 使用 Google ADK CLI 部署到 Agent Engine

- **`scripts/get_ngrok_url.ps1`**
  - 快速獲取當前 ngrok 公開 URL
  - 測試 ngrok 連接狀態
  - 提供配置建議

- **`scripts/delete_qwen3_agents.ps1`**
  - 刪除所有 Qwen3 Agent Engine 實例
  - 用於清理舊的部署
  - 自動查找並刪除包含 "Qwen3" 的 Agent

#### 監控工具
- **`tools/monitor_ollama_usage.py`**
  - 監控本地 Ollama 服務狀態
  - 顯示可用模型、運行中的調用
  - 查看 Ollama 版本信息

- **`tools/monitor_gcp_agent_engine.py`**
  - 監控 GCP Agent Engine 的使用情況
  - 查詢最近的調用日誌
  - 顯示 Agent 基本信息

- **`tools/monitor_all.py`**
  - 完整監控儀表板
  - 同時顯示本地和雲端的使用情況
  - 提供一站式監控視圖

- **`tools/check_adk_raw_output.py`**
  - 檢查 Agent 的原始輸出格式
  - 顯示思考標籤的檢查結果
  - 用於調試和驗證過濾功能

- **`tools/debug_thinking_output.py`**
  - 調試思考過程輸出
  - 分析模型回應格式
  - 驗證過濾邏輯

#### 測試工具
- **`tests/test_qwen3_simple.py`**
  - 簡單的單次測試
  - 快速驗證 Agent 功能

- **`tests/test_qwen3_local.py`**
  - 本地環境完整測試
  - 測試本地 Ollama 連接

- **`tests/test_qwen3_cloud_simulation.py`**
  - 模擬雲端環境測試
  - 使用 ngrok URL 測試，驗證雲端可訪問性

- **`tests/test_ngrok_connection.py`**
  - 測試 ngrok URL 連接
  - 驗證 ngrok 隧道是否正常

- **`tests/test_qwen3_setup.py`**
  - 檢查 Agent 配置
  - 驗證環境變數設置

- **`tests/test_filter_thinking.py`**
  - 測試思考過程過濾功能
  - 驗證過濾邏輯是否正確

- **`tests/test_filter_comparison.py`**
  - 比較不同過濾方法的效果
  - 測試各種過濾策略

- **`tests/test_json_vs_filter.py`**
  - 比較 JSON Structured Outputs 與過濾方式的效果
  - 測試不同輸出格式

- **`tests/test_ollama_think_tags.py`**
  - 測試 Ollama 思考標籤格式
  - 驗證標籤解析邏輯

- **`tests/test_raw_response.py`**
  - 測試原始回應格式
  - 檢查模型輸出結構

- **`tests/test_structured_output.py`**
  - 測試結構化輸出功能
  - 驗證 JSON Schema 配置

- **`tests/generate_html_table.py`**
  - 生成測試結果的 HTML 表格
  - 用於視覺化測試結果

### 工具工作流程

```
用戶操作流程:
1. 啟動 ngrok (手動或腳本)
   └─> 獲得公開 URL
   
2. 更新配置 (config.py)
   └─> 設置 LOCAL_OLLAMA_URL
   
3. 本地測試 (test_*.py)
   └─> 驗證功能正常
   
4. 部署到 GCP (deploy_qwen3_agent.ps1)
   └─> 創建 Agent Engine 實例
   
5. 監控使用 (monitor_*.py)
   └─> 查看調用情況和日誌
```

### 技術實現細節

**LiteLLM 配置**
- Provider: `ollama_chat` (而非 `ollama`，避免無限工具調用)
- API Base: ngrok 公開 URL
- 環境變數: `OLLAMA_API_BASE` 必須設置（LiteLLM v1.65.5+ 要求）

**Agent Engine 配置**
- 模型: LiteLLM 包裝的 Ollama 模型
- 會話: 使用 InMemorySessionService（本地測試）或雲端 Session Service
- Instruction: 強化的系統性回答框架
- JSON Schema: 使用結構化輸出確保回應格式一致，避免思考過程混入輸出
- 過濾機制: 自動過濾思考標籤和思考過程文字

**網路連接**
- 本地: Ollama 運行在 localhost:11434
- ngrok: 將 localhost:11434 映射到公開 URL
- GCP: Agent Engine 透過 ngrok URL 訪問本地服務

---

## 🏗️ 系統架構

### 整體架構圖

這張圖展示整個系統的組成和連接方式：

```mermaid
graph TB
    subgraph "本地環境 (筆電)"
        A[Ollama 服務<br/>localhost:11434] --> B[ngrok 隧道<br/>公開 URL]
        B --> C[互聯網]
    end
    
    subgraph "Google Cloud Platform"
        C --> D[Google Agent Engine]
        D --> E[LiteLLM 模型包裝器]
        E --> F[Qwen3 Agent]
    end
    
    subgraph "用戶端"
        G[GCP Console<br/>或 API] --> D
        D --> H[回應結果]
    end
    
    style A fill:#e1f5ff
    style B fill:#fff4e1
    style D fill:#e8f5e9
    style F fill:#f3e5f5
```

### 數據流向圖

這張圖展示從用戶提問到獲得回應的完整流程：

```mermaid
sequenceDiagram
    participant User as 用戶
    participant GCP as GCP Agent Engine
    participant LiteLLM as LiteLLM
    participant ngrok as ngrok 隧道
    participant Ollama as 本地 Ollama
    participant Model as Qwen3:1.7b 模型
    
    User->>GCP: 發送問題
    GCP->>LiteLLM: 調用模型
    LiteLLM->>ngrok: HTTP 請求 (ngrok URL)
    ngrok->>Ollama: 轉發到 localhost:11434
    Ollama->>Model: 推理請求
    Model->>Ollama: 生成回應
    Ollama->>ngrok: 返回結果
    ngrok->>LiteLLM: 返回結果
    LiteLLM->>GCP: 返回結果
    GCP->>User: 顯示回應
```

---

## 📦 前置準備

### 1. 系統需求

- **作業系統**: Windows 10/11
- **Python**: 3.13（已安裝並可用 `py -3.13` 調用）
- **Google Cloud SDK**: 已安裝並配置
- **Ollama**: 已安裝並運行
- **ngrok**: 已下載（`ngrok.exe`）

### 2. 必要軟體檢查

```powershell
# 檢查 Python
py -3.13 --version

# 檢查 gcloud
gcloud --version

# 檢查 Ollama（應該返回模型列表）
curl http://localhost:11434/api/tags

# 檢查 ngrok
Test-Path ngrok.exe
```

### 3. GCP 專案準備

- **專案 ID**: `gen-lang-client-0927009312`
- **區域**: `us-central1`
- **已啟用 API**: Vertex AI API, Agent Engine API
- **認證**: 已執行 `gcloud auth application-default login`

---

## 🔧 環境設置

### 步驟 1: 創建虛擬環境

```powershell
# 創建 Python 3.13 虛擬環境
py -3.13 -m venv .venv313

# 啟用虛擬環境
.\.venv313\Scripts\Activate.ps1
```

### 步驟 2: 安裝依賴

```powershell
# 升級 pip
python -m pip install --upgrade pip

# 安裝項目依賴
python -m pip install -r requirements.txt

# 安裝 ADK 套件
python -m pip install 'google-cloud-aiplatform[agent_engines,adk]>=1.112.0'
python -m pip install 'google-adk[cli]'
```

### 步驟 3: 驗證安裝

```powershell
# 檢查 ADK 是否可用
adk --version

# 檢查 Google Cloud 認證
gcloud auth application-default print-access-token
```

---

## 🌐 ngrok 設置

### 步驟 1: 啟動 ngrok

**方式一：手動啟動（推薦）**

```powershell
# 啟動 ngrok（最小化視窗）
Start-Process -FilePath ".\ngrok.exe" -ArgumentList "http","11434" -WindowStyle Minimized

# 等待 3-5 秒讓 ngrok 啟動
Start-Sleep -Seconds 5
```

**方式二：使用腳本**

```powershell
.\scripts\get_ngrok_url.ps1
```

### 步驟 2: 獲取 ngrok URL

```powershell
# 方法一：使用腳本（推薦）
.\scripts\get_ngrok_url.ps1

# 方法二：使用 API
$tunnels = Invoke-RestMethod -Uri "http://localhost:4040/api/tunnels"
$ngrokUrl = $tunnels.tunnels[0].public_url
Write-Host "ngrok URL: $ngrokUrl"

# 方法三：訪問控制台
# 打開瀏覽器訪問: http://localhost:4040
```

### 步驟 3: 驗證 ngrok 連接

```powershell
# 測試連接
python tests\test_ngrok_connection.py

# 或手動測試
curl https://your-ngrok-url.ngrok-free.dev/api/tags
```

**預期結果**: 應該返回 Ollama 模型列表（JSON 格式）

### ⚠️ 重要提醒

1. **保持 ngrok 運行**: 必須保持 ngrok 進程運行，否則 GCP 無法訪問
2. **URL 會改變**: 每次重啟 ngrok，URL 都會改變，需要更新配置
3. **免費版限制**: ngrok 免費版可能有流量限制

---

## ⚙️ Agent 配置

### 步驟 1: 更新 ngrok URL

編輯 `qwen3_agent/config.py`：

```python
LOCAL_OLLAMA_URL = os.getenv(
    "LOCAL_OLLAMA_URL",
    "https://your-ngrok-url.ngrok-free.dev",  # 替換為實際的 ngrok URL
)
```

### 步驟 2: 確認模型名稱

確認 `qwen3_agent/config.py` 中的模型名稱：

```python
OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME", "qwen3:1.7b")
```

確保 Ollama 中已下載此模型：

```powershell
ollama list
# 應該看到 qwen3:1.7b
```

如果沒有，執行：

```powershell
ollama pull qwen3:1.7b
```

### 步驟 3: 檢查 INSTRUCTION

`qwen3_agent/config.py` 中的 `QWEN3_INSTRUCTION` 已配置為通用型智慧助理，提供系統性回答。如需調整，可修改此變數。

### 步驟 4: 本地測試（可選但推薦）

```powershell
# 簡單測試
python tests\test_qwen3_simple.py

# 本地完整測試
python tests\test_qwen3_local.py

# 模擬雲端測試
python tests\test_qwen3_cloud_simulation.py
```

---

## 🚀 部署到 GCP

### 步驟 1: 設置環境變數

```powershell
$env:GOOGLE_CLOUD_PROJECT = "gen-lang-client-0927009312"
$env:GOOGLE_CLOUD_REGION = "us-central1"
```

### 步驟 2: 確認虛擬環境已啟用

```powershell
# 如果還沒啟用
.\.venv313\Scripts\Activate.ps1
```

### 步驟 3: 執行部署

**方式一：使用部署腳本（推薦）**

```powershell
.\scripts\deploy_qwen3_agent.ps1
```

**方式二：手動部署**

```powershell
adk deploy agent_engine \
  --project=gen-lang-client-0927009312 \
  --region=us-central1 \
  --display_name="Qwen3 Local Model Agent" \
  --description="通用型智慧助理，提供系統性、結構化的準確回答" \
  qwen3_agent
```

### 步驟 4: 等待部署完成

部署過程可能需要 2-5 分鐘，會看到類似輸出：

```
Staging all files...
Copying agent source code...
Resolving files and dependencies...
Deploying to agent engine...
✅ Created agent engine: projects/.../reasoningEngines/...
```

**記錄 Agent Engine ID**: 部署成功後會顯示 Agent Engine ID，請記錄下來。

---

## ✅ 測試驗證

### 步驟 1: 在 GCP Console 測試

1. 打開 GCP Console:
   ```
   https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project=gen-lang-client-0927009312
   ```

2. 找到部署的 Agent: "Qwen3 Local Model Agent"

3. 點擊進入 Agent 詳情頁面

4. 使用測試介面發送問題：
   - "你好，請簡單介紹你自己"
   - "1+1等於多少？"
   - "什麼是 Python？"

### 步驟 2: 使用監控工具驗證

```powershell
# 查看本地 Ollama 使用情況
python tools\monitor_ollama_usage.py

# 查看 GCP Agent Engine 日誌
python tools\monitor_gcp_agent_engine.py --minutes 30

# 完整監控儀表板
python tools\monitor_all.py
```

### 步驟 3: 檢查連接狀態

```powershell
# 檢查 ngrok 是否運行
Get-Process -Name "ngrok" -ErrorAction SilentlyContinue

# 檢查 Ollama 是否運行
curl http://localhost:11434/api/tags
```

---

## 📊 監控與維護

### 日常監控

#### 1. 本地 Ollama 監控

```powershell
python tools\monitor_ollama_usage.py
```

**查看內容**:
- Ollama 版本
- 可用模型列表
- 當前運行中的調用

#### 2. GCP Agent Engine 監控

```powershell
python tools\monitor_gcp_agent_engine.py --minutes 60
```

**查看內容**:
- Agent 基本信息
- 最近的調用日誌
- 錯誤和警告

#### 3. 完整監控儀表板

```powershell
python tools\monitor_all.py
```

**同時顯示**: 本地 Ollama 和 GCP Agent Engine 的使用情況

#### 4. 快速監控命令

**查看本地 Ollama 當前狀態**:
```powershell
python tools\monitor_ollama_usage.py
```

**查看 GCP Agent 最近調用**:
```powershell
python tools\monitor_gcp_agent_engine.py --minutes 30
```

**直接查詢 Ollama API**:
```powershell
# 檢查 Ollama 是否運行
curl http://localhost:11434/api/tags

# 查看當前運行進程
curl http://localhost:11434/api/ps
```

**GCP Console 查看**:
- Agent Engine 詳情: https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project=gen-lang-client-0927009312
- 日誌查看器: https://console.cloud.google.com/logs/query?project=gen-lang-client-0927009312

### 維護任務

#### 定期檢查清單

- [ ] ngrok 是否正常運行
- [ ] Ollama 服務是否正常
- [ ] ngrok URL 是否改變（如果改變需重新部署）
- [ ] Agent 回應是否正常
- [ ] 監控日誌是否有錯誤

#### ngrok URL 改變處理

如果 ngrok URL 改變了：

1. **獲取新 URL**:
   ```powershell
   .\scripts\get_ngrok_url.ps1
   ```

2. **更新配置**:
   編輯 `qwen3_agent/config.py`，更新 `LOCAL_OLLAMA_URL`

3. **重新部署**:
   ```powershell
   .\scripts\deploy_qwen3_agent.ps1
   ```

#### 刪除 Agent Engine 實例

如果需要刪除已部署的 Agent Engine 實例：

```powershell
.\scripts\delete_qwen3_agents.ps1
```

這會自動查找並刪除所有包含 "Qwen3" 的 Agent Engine 實例。

---

## 🔧 故障排除

### 問題 1: ngrok 無法連接

**症狀**: `test_ngrok_connection.py` 失敗

**解決步驟**:
1. 檢查 ngrok 是否運行: `Get-Process -Name "ngrok"`
2. 檢查 Ollama 是否運行: `curl http://localhost:11434/api/tags`
3. 重啟 ngrok:
   ```powershell
   Stop-Process -Name "ngrok" -Force
   Start-Process -FilePath ".\ngrok.exe" -ArgumentList "http","11434" -WindowStyle Minimized
   ```

### 問題 2: GCP 無法訪問本地服務

**症狀**: Agent 回應錯誤 "Agent finished execution without providing any response"

**解決步驟**:
1. 確認 ngrok 正在運行
2. 測試 ngrok URL 可訪問性: `python tests\test_ngrok_connection.py`
3. 檢查 `config.py` 中的 URL 是否正確
4. 確認 Ollama 服務正常運行

### 問題 3: 部署失敗

**症狀**: `adk deploy` 命令失敗

**解決步驟**:
1. 檢查 Google Cloud 認證:
   ```powershell
   gcloud auth application-default print-access-token
   ```
2. 檢查專案權限
3. 確認 Vertex AI API 已啟用
4. 檢查虛擬環境和依賴是否正確安裝

### 問題 4: Agent 回應包含思考過程

**症狀**: Agent 回答時會輸出 "我需要...", "首先..." 等思考過程或 `<think>...</think>` 標籤

**解決步驟**:
1. 檢查 `qwen3_agent/config.py` 中的 `QWEN3_INSTRUCTION`
2. 確認已使用最新版本（包含禁止思考過程的指令）
3. 檢查 `qwen3_agent/agent.py` 中的 `after_model_filter_callback` 是否正常運作
4. 如果模型輸出包含 `<think>` 標籤，過濾函數會自動移除
5. 重新部署 Agent

**技術說明**:
- Qwen3 模型支援思考模式，思考過程會包裹在 `<think>...</think>` 標籤中
- Agent 已實現自動過濾機制，會在模型回應後自動移除思考標籤和思考過程文字
- Agent 使用 JSON Schema 結構化輸出，確保回應格式一致
- 如果 JSON 解析失敗，系統會自動回退到過濾機制
- 如需查看原始輸出，可使用 `python tools/check_adk_raw_output.py`

### 問題 5: 模型回應慢或超時

**症狀**: 請求超時或回應很慢

**解決步驟**:
1. 檢查本地 Ollama 性能
2. 檢查網路連接（ngrok 可能有限制）
3. 考慮使用更快的模型或優化配置

---

## 📝 快速參考

### 常用命令

```powershell
# 啟動 ngrok
Start-Process -FilePath ".\ngrok.exe" -ArgumentList "http","11434" -WindowStyle Minimized

# 獲取 ngrok URL
.\scripts\get_ngrok_url.ps1

# 測試連接
python tests\test_ngrok_connection.py

# 部署 Agent
.\scripts\deploy_qwen3_agent.ps1

# 監控
python tools\monitor_all.py
```

### 完整工具使用指南

#### 階段一：環境設置階段

| 工具 | 用途 | 執行時機 |
|------|------|---------|
| `py -3.13 --version` | 檢查 Python | 首次設置 |
| `gcloud --version` | 檢查 GCP SDK | 首次設置 |
| `curl http://localhost:11434/api/tags` | 檢查 Ollama | 每次使用前 |

#### 階段二：ngrok 設置階段

| 工具 | 用途 | 執行時機 |
|------|------|---------|
| `ngrok.exe` | 啟動網路隧道 | 每次部署前 |
| `scripts/get_ngrok_url.ps1` | 獲取公開 URL | ngrok 啟動後 |
| `tests/test_ngrok_connection.py` | 驗證連接 | 獲取 URL 後 |

#### 階段三：配置階段

| 工具 | 用途 | 執行時機 |
|------|------|---------|
| `qwen3_agent/config.py` | 編輯配置文件 | 獲取 ngrok URL 後 |
| `tests/test_qwen3_setup.py` | 驗證配置 | 配置修改後 |

#### 階段四：測試階段

| 工具 | 用途 | 執行時機 |
|------|------|---------|
| `tests/test_qwen3_simple.py` | 快速功能測試 | 配置完成後 |
| `tests/test_qwen3_local.py` | 本地完整測試 | 部署前驗證 |
| `tests/test_qwen3_cloud_simulation.py` | 雲端模擬測試 | 部署前最終驗證 |

#### 階段五：部署階段

| 工具 | 用途 | 執行時機 |
|------|------|---------|
| `scripts/deploy_qwen3_agent.ps1` | 自動化部署 | 測試通過後 |

#### 階段六：監控維護階段

| 工具 | 用途 | 執行時機 |
|------|------|---------|
| `tools/monitor_ollama_usage.py` | 查看本地使用情況 | 部署後、日常維護 |
| `tools/monitor_gcp_agent_engine.py` | 查看 GCP 日誌 | 部署後、故障排除 |
| `tools/monitor_all.py` | 完整監控視圖 | 定期檢查 |

### 工具依賴關係

```
ngrok.exe (網路隧道)
    ↓
get_ngrok_url.ps1 (獲取 URL)
    ↓
test_ngrok_connection.py (驗證連接)
    ↓
config.py (更新配置)
    ↓
test_qwen3_*.py (測試功能)
    ↓
deploy_qwen3_agent.ps1 (部署)
    ↓
monitor_*.py (監控使用)
```

### 重要文件位置

- **Agent 配置**: `qwen3_agent/config.py`
- **Agent 邏輯**: `qwen3_agent/agent.py`
- **JSON 解析**: `qwen3_agent/json_response_parser.py`
- **部署腳本**: `scripts/deploy_qwen3_agent.ps1`
- **刪除腳本**: `scripts/delete_qwen3_agents.ps1`
- **監控工具**: `tools/monitor_*.py`
- **調試工具**: `tools/check_*.py`, `tools/debug_*.py`
- **測試工具**: `tests/test_*.py`

### 重要 URL

- **GCP Console**: https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project=gen-lang-client-0927009312
- **ngrok 控制台**: http://localhost:4040
- **Ollama API**: http://localhost:11434

---

## 🎯 最佳實踐

### 1. 部署前檢查

- ✅ ngrok 已啟動並可訪問
- ✅ Ollama 服務正常運行
- ✅ 模型已下載（qwen3:1.7b）
- ✅ 本地測試通過
- ✅ 配置已更新（ngrok URL）

### 2. 部署後驗證

- ✅ 在 GCP Console 測試 Agent
- ✅ 檢查監控日誌
- ✅ 確認回應正常且不包含思考過程

### 3. 日常維護

- 定期檢查 ngrok 狀態
- 監控 Agent 使用情況
- 檢查錯誤日誌
- 備份重要配置

---

## 📁 專案結構

### 完整目錄結構

```
googel_adk_test/
│
├── qwen3_agent/              # 🔵 Agent 核心代碼
│   ├── agent.py              # Agent 主要邏輯（包含過濾功能）
│   ├── config.py             # 配置文件（含強化 INSTRUCTION）
│   ├── json_response_parser.py  # JSON 回應解析器
│   ├── json_schema_models.py    # JSON Schema 模型定義
│   ├── structured_output_config.py  # 結構化輸出配置
│   ├── __init__.py
│   └── requirements.txt
│
├── docs/                     # 📚 文檔
│   └── COMPLETE_GUIDE.md     # ⭐ 完整教戰手冊
│
├── scripts/                  # 🔧 部署和工具腳本
│   ├── README.md             # 腳本說明
│   ├── deploy_qwen3_agent.ps1    # 主要部署腳本
│   ├── get_ngrok_url.ps1         # 獲取 ngrok URL
│   └── delete_qwen3_agents.ps1  # 刪除 Agent Engine 實例
│
├── tests/                    # 🧪 測試工具
│   ├── README.md             # 測試說明
│   ├── test_ngrok_connection.py
│   ├── test_qwen3_cloud_simulation.py
│   ├── test_qwen3_local.py
│   ├── test_qwen3_setup.py
│   ├── test_qwen3_simple.py
│   ├── test_filter_thinking.py
│   ├── test_filter_comparison.py
│   ├── test_json_vs_filter.py
│   ├── test_ollama_think_tags.py
│   ├── test_raw_response.py
│   ├── test_structured_output.py
│   └── generate_html_table.py
│
├── tools/                    # 📊 監控工具
│   ├── README.md             # 監控工具說明
│   ├── monitor_all.py            # 完整監控儀表板
│   ├── monitor_gcp_agent_engine.py  # GCP Agent Engine 監控
│   ├── monitor_ollama_usage.py     # Ollama 使用情況監控
│   ├── check_adk_raw_output.py     # 檢查原始輸出格式
│   └── debug_thinking_output.py    # 調試思考過程輸出
│
├── ngrok.exe                 # ngrok 工具
├── ngrok.zip                 # ngrok 壓縮包
├── requirements.txt          # 項目依賴
├── README.md                 # 項目總覽（主要入口）
│
└── archive/                  # 📦 封存的舊文件
    └── (所有不再使用的舊文件)
```

### 資料夾說明

**qwen3_agent/** - Agent 核心代碼
- `agent.py`: 創建 Agent 的主要邏輯，包含 LiteLLM 配置、JSON Schema 支援和思考過程過濾功能
- `config.py`: 配置文件，包含 Ollama URL、模型名稱、INSTRUCTION、思考過程指示詞
- `json_response_parser.py`: JSON 回應解析器，用於解析結構化輸出，提取 answer 字段
- `json_schema_models.py`: JSON Schema 模型定義，定義結構化輸出格式（AnswerResponse）
- `structured_output_config.py`: 結構化輸出配置，用於配置 JSON Schema 格式

**scripts/** - 可執行腳本
- `deploy_qwen3_agent.ps1`: 自動化部署流程
- `get_ngrok_url.ps1`: 獲取 ngrok URL
- `delete_qwen3_agents.ps1`: 刪除 Agent Engine 實例

**tests/** - 測試工具
- 基本測試：`test_qwen3_simple.py`, `test_qwen3_local.py`, `test_qwen3_cloud_simulation.py`
- 配置測試：`test_qwen3_setup.py`, `test_ngrok_connection.py`
- 過濾功能測試：`test_filter_thinking.py`, `test_filter_comparison.py`, `test_ollama_think_tags.py`
- 輸出格式測試：`test_json_vs_filter.py`, `test_raw_response.py`, `test_structured_output.py`
- 工具腳本：`generate_html_table.py`（生成測試結果表格）

**tools/** - 監控和調試工具
- 監控工具：`monitor_ollama_usage.py`, `monitor_gcp_agent_engine.py`, `monitor_all.py`
- 調試工具：`check_adk_raw_output.py`, `debug_thinking_output.py`

**archive/** - 封存文件
- 所有舊的、不再使用的文件

### 命令執行位置

所有命令都應該從**專案根目錄**執行：

```powershell
# 正確
.\scripts\deploy_qwen3_agent.ps1
python tests\test_qwen3_simple.py
python tools\monitor_all.py

# 錯誤（不要進入子資料夾執行）
cd scripts
.\deploy_qwen3_agent.ps1  # 會找不到文件
```

---

## 🆘 獲取幫助

如果遇到問題：

1. 檢查本文檔的「故障排除」章節
2. 查看 GCP Console 的日誌
3. 使用監控工具診斷問題
4. 檢查 `archive/` 資料夾中的舊文檔（可能有相關信息）

---

**最後更新**: 2025-12-10
**版本**: 1.0

