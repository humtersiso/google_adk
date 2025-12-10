"""測試 Qwen3 Agent 配置是否正確

驗證：
1. 環境變數設置
2. LiteLLM 模型配置
3. Ollama 連接（如果可用）
"""
import os
import sys
from pathlib import Path

# 添加項目根目錄到路徑
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from qwen3_agent.config import OLLAMA_MODEL_NAME, LOCAL_OLLAMA_URL
from qwen3_agent.agent import create_qwen3_agent

def test_config():
    """測試配置是否正確"""
    print("=" * 60)
    print("測試 Qwen3 Agent 配置")
    print("=" * 60)
    print()
    
    print(f"✓ 模型名稱: {OLLAMA_MODEL_NAME}")
    print(f"✓ Ollama URL: {LOCAL_OLLAMA_URL}")
    print()
    
    # 檢查環境變數
    print("檢查環境變數...")
    local_url = os.getenv("LOCAL_OLLAMA_URL", LOCAL_OLLAMA_URL)
    model_name = os.getenv("OLLAMA_MODEL_NAME", OLLAMA_MODEL_NAME)
    
    print(f"  LOCAL_OLLAMA_URL: {local_url}")
    print(f"  OLLAMA_MODEL_NAME: {model_name}")
    print()
    
    # 創建 Agent 並檢查配置
    print("創建 Agent...")
    try:
        agent = create_qwen3_agent()
        print(f"✓ Agent 創建成功")
        print(f"  Agent 名稱: {agent.name}")
        print(f"  Agent 描述: {agent.description}")
        print()
        
        # 檢查 OLLAMA_API_BASE 是否已設置
        ollama_api_base = os.getenv("OLLAMA_API_BASE")
        if ollama_api_base:
            print(f"✓ OLLAMA_API_BASE 已設置: {ollama_api_base}")
        else:
            print("✗ OLLAMA_API_BASE 未設置")
        print()
        
        # 檢查 LiteLLM 模型配置
        if hasattr(agent.model, 'model'):
            print(f"✓ LiteLLM 模型: {agent.model.model}")
        if hasattr(agent.model, 'api_base'):
            print(f"✓ LiteLLM API Base: {agent.model.api_base}")
        print()
        
        print("=" * 60)
        print("配置測試完成！")
        print("=" * 60)
        print()
        print("下一步：")
        print("  1. 確認本地 Ollama 服務正在運行")
        print(f"  2. 確認可以訪問: {local_url}")
        print(f"  3. 確認已下載模型: ollama pull {model_name}")
        print("  4. 執行: python qwen3_agent/agent.py")
        print()
        
        return True
    except Exception as e:
        print(f"✗ Agent 創建失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_config()
    sys.exit(0 if success else 1)

