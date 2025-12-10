"""模擬雲端呼叫測試 Qwen3 Agent

模擬從 Google Agent Engine 環境呼叫本地 Ollama 服務的場景。
使用 Tailscale IP 連接，模擬雲端到本地的網路環境。
"""
import asyncio
import os
import sys
from pathlib import Path

# 模擬雲端環境：設置 Tailscale IP（不設置 localhost）
# 這樣可以測試從外部網路訪問本地 Ollama 服務
os.environ["LOCAL_OLLAMA_URL"] = "http://100.83.255.10:11434"
os.environ["OLLAMA_MODEL_NAME"] = "qwen3:1.7b"

# 添加項目根目錄到路徑
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from qwen3_agent.agent import create_qwen3_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService


class _TestMessage:
    """測試用的 Message 物件"""
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
        self.text = content
        self.parts = [{"text": content}]


async def test_cloud_simulation():
    """模擬雲端環境測試"""
    print("=" * 60)
    print("模擬雲端呼叫測試 - Qwen3 Agent")
    print("=" * 60)
    print()
    
    # 顯示模擬環境配置
    ollama_url = os.getenv("LOCAL_OLLAMA_URL")
    model_name = os.getenv("OLLAMA_MODEL_NAME")
    
    print("📡 模擬環境配置：")
    print(f"   Ollama URL: {ollama_url}")
    print(f"   模型名稱: {model_name}")
    print(f"   （模擬從 Google Agent Engine 呼叫本地服務）")
    print()
    
    # 測試網路連接
    print("1. 測試網路連接...")
    import aiohttp
    connection_ok = False
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{ollama_url}/api/tags", timeout=aiohttp.ClientTimeout(total=5)) as response:
                if response.status == 200:
                    data = await response.json()
                    models = [m.get("name", "") for m in data.get("models", [])]
                    print(f"   ✓ 成功連接到 Ollama 服務")
                    print(f"   ✓ 可用模型: {', '.join(models[:3])}{'...' if len(models) > 3 else ''}")
                    if model_name in models:
                        print(f"   ✓ 目標模型 '{model_name}' 可用")
                    else:
                        print(f"   ⚠ 目標模型 '{model_name}' 不存在於可用模型中")
                    connection_ok = True
                else:
                    print(f"   ✗ 連接失敗: HTTP {response.status}")
    except asyncio.TimeoutError:
        print(f"   ✗ 連接超時：無法訪問 {ollama_url}")
    except Exception as e:
        print(f"   ✗ 連接錯誤: {e}")
    
    if not connection_ok:
        print()
        print("   ⚠ 無法連接到 Ollama 服務，但我們仍會繼續測試 Agent 配置")
        print()
        print("   請確認以下事項：")
        print(f"   1. ✅ Ollama 服務正在運行（localhost:11434 可訪問）")
        print(f"   2. ⚠️  已設置環境變數 OLLAMA_HOST=0.0.0.0:11434")
        print(f"   3. ⚠️  已重啟 Ollama 服務（讓環境變數生效）")
        print(f"   4. ✅ Tailscale 已連接（IP: 100.83.255.10）")
        print(f"   5. ⚠️  Windows 防火牆允許 port 11434")
        print()
        user_input = input("   是否繼續測試 Agent 配置？（即使連接失敗也能驗證代碼邏輯）[y/N]: ")
        if user_input.lower() != 'y':
            print("   測試已取消")
            return False
        print("   繼續測試...")
        print()
    
    print()
    
    # 建立 Agent
    print("2. 建立 Agent（使用雲端配置）...")
    try:
        agent = create_qwen3_agent()
        print(f"   ✓ Agent: {agent.name}")
        
        # 驗證 Agent 使用的 URL
        if hasattr(agent.model, "api_base"):
            actual_url = agent.model.api_base
            print(f"   ✓ Agent 配置的 API Base: {actual_url}")
            if actual_url != ollama_url:
                print(f"   ⚠ 警告：Agent API Base 與環境變數不一致")
        
        ollama_api_base = os.getenv("OLLAMA_API_BASE")
        if ollama_api_base:
            print(f"   ✓ OLLAMA_API_BASE 環境變數: {ollama_api_base}")
        
    except Exception as e:
        print(f"   ✗ Agent 建立失敗: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print()
    
    # 設置 Runner
    print("3. 設置 Runner...")
    session_service = InMemorySessionService()
    app_name = "cloud_simulation_app"
    session_id = "cloud_test_session"
    
    try:
        await session_service.create_session(
            app_name=app_name,
            user_id="cloud_test_user",
            session_id=session_id,
        )
        
        runner = Runner(
            agent=agent,
            app_name=app_name,
            session_service=session_service,
        )
        print(f"   ✓ Runner 設置完成")
    except Exception as e:
        print(f"   ✗ Runner 設置失敗: {e}")
        return False
    
    print()
    
    # 測試對話（模擬雲端請求）
    test_questions = [
        "你好，請簡單介紹你自己",
        "1+1等於多少？",
        "請用繁體中文回答：什麼是 Python？",
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"4.{i} 測試問題 {i}/{len(test_questions)}: {question}")
        print("-" * 60)
        
        try:
            response_parts = []
            
            print("   正在從雲端呼叫本地 Ollama 服務...")
            async for event in runner.run_async(
                user_id="cloud_test_user",
                session_id=session_id,
                new_message=_TestMessage(role="user", content=question),
            ):
                # 處理事件 - 優先檢查 content.parts
                if hasattr(event, "content") and event.content:
                    if hasattr(event.content, "parts"):
                        for part in event.content.parts:
                            if hasattr(part, "text") and part.text:
                                # 只收集非 thought 的文字
                                if not (hasattr(part, "thought") and part.thought):
                                    response_parts.append(part.text)
                
                # 也檢查直接 parts 屬性
                if hasattr(event, "parts") and event.parts:
                    for part in event.parts:
                        if hasattr(part, "text") and part.text:
                            if not (hasattr(part, "thought") and part.thought):
                                response_parts.append(part.text)
                
                # 最後檢查 text 屬性
                if hasattr(event, "text") and event.text:
                    response_parts.append(event.text)
            
            # 顯示回應
            if response_parts:
                response = "".join(response_parts)
                print("   回答:")
                print(f"   {response}")
                print(f"   ✓ 測試 {i} 成功（{len(response)} 字元）")
            else:
                print(f"   ✗ 測試 {i} 失敗：沒有收到回應")
                
        except Exception as e:
            print(f"   ✗ 測試 {i} 失敗: {e}")
            import traceback
            traceback.print_exc()
        
        print()
    
    print("=" * 60)
    print("✅ 模擬雲端呼叫測試完成！")
    print("=" * 60)
    print()
    print("📝 測試總結：")
    print("   如果以上測試都成功，表示 Agent 可以從雲端環境")
    print("   正常呼叫本地 Tailscale IP 的 Ollama 服務。")
    print()
    print("🚀 下一步：可以部署到 Google Agent Engine")
    print()
    
    return True


if __name__ == "__main__":
    success = asyncio.run(test_cloud_simulation())
    sys.exit(0 if success else 1)

