# 專案結構說明

## 📁 完整目錄結構

```
googel_adk_test/
│
├── qwen3_agent/              # 🔵 Agent 核心代碼
│   ├── agent.py              # Agent 主要邏輯
│   ├── config.py             # 配置文件（含強化 INSTRUCTION）
│   ├── __init__.py
│   └── requirements.txt
│
├── docs/                     # 📚 文檔
│   ├── README.md             # 文檔目錄說明
│   ├── COMPLETE_GUIDE.md     # ⭐ 完整教戰手冊
│   ├── ARCHITECTURE_DIAGRAMS.md  # 架構圖 Mermaid 代碼
│   ├── DEPLOYMENT_INSTRUCTION_UPGRADE.md  # 部署說明
│   ├── MONITORING_GUIDE.md   # 監控指南
│   ├── QUICK_MONITORING.md   # 快速監控參考
│   └── PROJECT_STRUCTURE.md  # 本文件
│
├── scripts/                  # 🔧 部署和工具腳本
│   ├── README.md             # 腳本說明
│   ├── deploy_qwen3_agent.ps1    # 主要部署腳本
│   └── get_ngrok_url.ps1         # 獲取 ngrok URL
│
├── tests/                    # 🧪 測試工具
│   ├── README.md             # 測試說明
│   ├── test_ngrok_connection.py
│   ├── test_qwen3_cloud_simulation.py
│   ├── test_qwen3_local.py
│   ├── test_qwen3_setup.py
│   └── test_qwen3_simple.py
│
├── tools/                    # 📊 監控工具
│   ├── README.md             # 監控工具說明
│   ├── monitor_all.py            # 完整監控儀表板
│   ├── monitor_gcp_agent_engine.py  # GCP Agent Engine 監控
│   └── monitor_ollama_usage.py     # Ollama 使用情況監控
│
├── ngrok.exe                 # ngrok 工具
├── ngrok.zip                 # ngrok 壓縮包
├── requirements.txt          # 項目依賴
├── README.md                 # 項目總覽（主要入口）
│
└── archive/                  # 📦 封存的舊文件
    └── (所有不再使用的舊文件)
```

## 📂 資料夾說明

### qwen3_agent/
**Agent 核心代碼**
- `agent.py`: 創建 Agent 的主要邏輯，包含 LiteLLM 配置
- `config.py`: 配置文件，包含 Ollama URL、模型名稱、INSTRUCTION
- `requirements.txt`: Agent 專用的依賴

### docs/
**所有文檔**
- 完整的操作手冊和參考文檔
- 架構圖 Mermaid 代碼
- 監控工具使用指南

### scripts/
**可執行腳本**
- 部署腳本：自動化部署流程
- 工具腳本：輔助工具（如獲取 ngrok URL）

### tests/
**測試工具**
- 各種測試腳本，用於驗證功能

### tools/
**監控工具**
- 用於監控 Ollama 和 GCP Agent Engine 的使用情況

### archive/
**封存文件**
- 所有舊的、不再使用的文件
- 需要時可以參考

## 🎯 使用流程

### 第一次使用

1. **閱讀文檔**: `docs/COMPLETE_GUIDE.md`
2. **設置環境**: 啟動 ngrok，更新配置
3. **執行部署**: `scripts/deploy_qwen3_agent.ps1`
4. **測試驗證**: 使用 `tests/` 中的工具
5. **監控維護**: 使用 `tools/` 中的工具

### 日常使用

- **部署**: `scripts/deploy_qwen3_agent.ps1`
- **監控**: `tools/monitor_all.py`
- **測試**: `tests/test_qwen3_*.py`
- **參考**: `docs/README.md` 查看文檔列表

## 📝 重要文件位置

| 用途 | 文件位置 |
|------|---------|
| 項目總覽 | `README.md` |
| 完整操作手冊 | `docs/COMPLETE_GUIDE.md` |
| 架構圖 | `docs/ARCHITECTURE_DIAGRAMS.md` |
| Agent 配置 | `qwen3_agent/config.py` |
| Agent 邏輯 | `qwen3_agent/agent.py` |
| 部署腳本 | `scripts/deploy_qwen3_agent.ps1` |
| 完整監控 | `tools/monitor_all.py` |

## 🔄 命令執行位置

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
