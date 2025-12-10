"""簡單的 Qwen3 Agent 本地測試

直接測試一次對話，不需要互動輸入。
"""
import asyncio
import os
import sys
from pathlib import Path

# 設置本地測試環境變數
os.environ["LOCAL_OLLAMA_URL"] = "http://localhost:11434"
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


async def test_simple():
    """簡單測試"""
    print("=" * 60)
    print("Qwen3 Agent 本地測試")
    print("=" * 60)
    print()
    
    # 建立 Agent
    print("1. 建立 Agent...")
    agent = create_qwen3_agent()
    print(f"   ✓ Agent: {agent.name}")
    print()
    
    # 設置 Runner
    print("2. 設置 Runner...")
    session_service = InMemorySessionService()
    app_name = "test_app"
    session_id = "test_session"
    
    await session_service.create_session(
        app_name=app_name,
        user_id="test_user",
        session_id=session_id,
    )
    
    runner = Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service,
    )
    print("   ✓ Runner 設置完成")
    print()
    
    # 測試對話
    test_question = "你好，1+1等於多少？"
    print(f"3. 測試問題: {test_question}")
    print("-" * 60)
    
    try:
        response_parts = []
        event_count = 0
        
        print("   正在等待回應...")
        async for event in runner.run_async(
            user_id="test_user",
            session_id=session_id,
            new_message=_TestMessage(role="user", content=test_question),
        ):
            event_count += 1
            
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
        
        print()
        
        # 顯示回應
        if response_parts:
            response = "".join(response_parts)
            print("回答:")
            print(response)
            print()
            print(f"✓ 測試成功！收到 {len(response)} 字元的回應")
        else:
            print(f"✗ 沒有收到回應（共 {event_count} 個事件）")
            
    except Exception as e:
        print(f"✗ 測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = asyncio.run(test_simple())
    sys.exit(0 if success else 1)

