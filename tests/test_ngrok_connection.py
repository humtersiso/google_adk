"""測試 ngrok 連接"""
import asyncio
import httpx
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qwen3_agent.config import LOCAL_OLLAMA_URL

async def test_ngrok():
    """測試 ngrok 連接"""
    print("=" * 60)
    print("測試 ngrok 連接")
    print("=" * 60)
    print(f"URL: {LOCAL_OLLAMA_URL}")
    print()
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # 測試連接
            print("測試連接...")
            response = await client.get(f"{LOCAL_OLLAMA_URL}/api/tags")
            
            if response.status_code == 200:
                data = response.json()
                models = data.get("models", [])
                print(f"✅ 連接成功！")
                print(f"可用模型: {', '.join([m.get('name', '') for m in models])}")
                return True
            else:
                print(f"❌ 連接失敗: HTTP {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ 連接錯誤: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_ngrok())
    sys.exit(0 if success else 1)

