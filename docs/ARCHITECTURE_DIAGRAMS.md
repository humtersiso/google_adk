# 架構圖 - Mermaid 代碼

本文檔包含所有架構圖的 Mermaid 代碼，可以直接複製到 Mermaid 編輯器中使用。

## 1. 系統架構圖

```mermaid
graph TB
    subgraph Local["本地環境 (筆電)"]
        A["Ollama 服務<br/>localhost:11434"] --> B["ngrok 隧道<br/>公開 URL"]
        B --> C["互聯網"]
    end
    
    subgraph GCP["Google Cloud Platform"]
        C --> D["Google Agent Engine"]
        D --> E["LiteLLM 模型包裝器"]
        E --> F["Qwen3 Agent"]
    end
    
    subgraph Client["用戶端"]
        G["GCP Console<br/>或 API"] --> D
        D --> H["回應結果"]
    end
    
    style A fill:#e1f5ff
    style B fill:#fff4e1
    style D fill:#e8f5e9
    style F fill:#f3e5f5
```

## 2. 數據流圖（時序圖）

```mermaid
sequenceDiagram
    participant User as 用戶
    participant GCP as GCP_Agent_Engine
    participant LiteLLM as LiteLLM
    participant ngrok as ngrok_隧道
    participant Ollama as 本地_Ollama
    participant Model as Qwen3模型
    
    User->>GCP: 發送問題
    GCP->>LiteLLM: 調用模型
    LiteLLM->>ngrok: HTTP請求
    ngrok->>Ollama: 轉發請求
    Ollama->>Model: 推理請求
    Model->>Ollama: 生成回應
    Ollama->>ngrok: 返回結果
    ngrok->>LiteLLM: 返回結果
    LiteLLM->>GCP: 返回結果
    GCP->>User: 顯示回應
```

## 3. 組件關係圖

```mermaid
graph LR
    subgraph Core["核心組件"]
        A["qwen3_agent/"] --> B["agent.py<br/>Agent邏輯"]
        A --> C["config.py<br/>配置與INSTRUCTION"]
    end
    
    subgraph Deploy["部署工具"]
        D["deploy_qwen3_agent.ps1"] --> E["ADK CLI"]
        E --> F["GCP Agent Engine"]
    end
    
    subgraph Monitor["監控工具"]
        G["monitor_ollama_usage.py"] --> H["本地Ollama"]
        I["monitor_gcp_agent_engine.py"] --> F
        J["monitor_all.py"] --> G
        J --> I
    end
    
    subgraph Test["測試工具"]
        K["test_qwen3_*.py"] --> A
    end
    
    style A fill:#e1f5ff
    style D fill:#fff4e1
    style G fill:#e8f5e9
```

## 4. 部署流程圖

```mermaid
flowchart TD
    A[開始] --> B[檢查環境]
    B --> C{環境就緒?}
    C -->|否| D[設置環境]
    D --> B
    C -->|是| E[啟動ngrok]
    E --> F[獲取ngrok_URL]
    F --> G[更新config.py]
    G --> H[本地測試]
    H --> I{測試通過?}
    I -->|否| J[檢查問題]
    J --> G
    I -->|是| K[部署到GCP]
    K --> L{部署成功?}
    L -->|否| M[檢查錯誤]
    M --> K
    L -->|是| N[驗證部署]
    N --> O[完成]
    
    style A fill:#e1f5ff
    style O fill:#c8e6c9
    style C fill:#fff4e1
    style I fill:#fff4e1
    style L fill:#fff4e1
```

## 5. 網路架構圖

```mermaid
graph TB
    subgraph LocalNet["本地網路"]
        A["筆電<br/>Windows"] --> B["Ollama<br/>localhost:11434"]
        A --> C["ngrok客戶端"]
        C --> D["ngrok雲端服務"]
    end
    
    subgraph Internet["互聯網"]
        D --> E["ngrok公開URL<br/>https://xxx.ngrok-free.dev"]
    end
    
    subgraph GoogleCloud["Google Cloud"]
        F["GCP Agent Engine"] --> E
        G["用戶"] --> F
    end
    
    style A fill:#e1f5ff
    style B fill:#e1f5ff
    style C fill:#fff4e1
    style D fill:#fff4e1
    style E fill:#fff4e1
    style F fill:#e8f5e9
```

## 6. 配置關係圖

```mermaid
graph TD
    A["config.py"] --> B["LOCAL_OLLAMA_URL<br/>ngrok URL"]
    A --> C["OLLAMA_MODEL_NAME<br/>qwen3:1.7b"]
    A --> D["QWEN3_INSTRUCTION<br/>系統性回答框架"]
    
    E["agent.py"] --> A
    E --> F["LiteLlm模型"]
    E --> G["Agent實例"]
    
    F --> B
    F --> C
    
    H["環境變數"] --> A
    I[".env文件"] --> A
    
    style A fill:#e1f5ff
    style E fill:#fff4e1
    style F fill:#e8f5e9
```

## 7. 監控架構圖

```mermaid
graph LR
    subgraph Target["監控目標"]
        A["本地Ollama"]
        B["GCP Agent Engine"]
    end
    
    subgraph Monitor["監控工具"]
        C["monitor_ollama_usage.py"] --> A
        D["monitor_gcp_agent_engine.py"] --> B
        E["monitor_all.py"] --> C
        E --> D
    end
    
    subgraph Output["輸出"]
        F["控制台輸出"]
        G["日誌文件"]
    end
    
    C --> F
    D --> F
    E --> F
    
    style A fill:#e1f5ff
    style B fill:#e8f5e9
    style E fill:#fff4e1
```

## 8. 測試流程圖

```mermaid
flowchart TD
    A[開始測試] --> B[本地測試]
    B --> C[test_qwen3_simple.py]
    C --> D{通過?}
    D -->|否| E[檢查Ollama]
    E --> C
    D -->|是| F[模擬雲端測試]
    F --> G[test_qwen3_cloud_simulation.py]
    G --> H{通過?}
    H -->|否| I[檢查ngrok]
    I --> G
    H -->|是| J[部署到GCP]
    J --> K[GCP_Console測試]
    K --> L{通過?}
    L -->|否| M[檢查配置]
    M --> J
    L -->|是| N[完成]
    
    style A fill:#e1f5ff
    style N fill:#c8e6c9
    style D fill:#fff4e1
    style H fill:#fff4e1
    style L fill:#fff4e1
```

## 使用說明

1. **Mermaid Live Editor**: https://mermaid.live/
   - 複製上述任一 Mermaid 代碼
   - 貼到編輯器中
   - 即可看到渲染後的圖表

2. **VS Code**: 安裝 Mermaid 擴展
   - 在 Markdown 文件中使用 ` ```mermaid ` 代碼塊
   - 即可預覽圖表

3. **GitHub/GitLab**: 直接在 Markdown 文件中使用
   - 支援 Mermaid 語法
   - 會自動渲染

## 圖表說明

- **系統架構圖**: 展示整體系統組件和連接關係
- **數據流圖**: 展示請求從用戶到模型的完整流程
- **組件關係圖**: 展示代碼組件之間的關係
- **部署流程圖**: 展示部署的步驟和決策點
- **網路架構圖**: 展示網路連接和數據流向
- **配置關係圖**: 展示配置文件和組件的關係
- **監控架構圖**: 展示監控工具的結構
- **測試流程圖**: 展示測試的步驟和流程

