"""本地測試 Qwen3 Agent

快速測試 Agent 是否能夠正常與本地 Ollama 連接並回應。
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
        self.parts = [{"text": content}]  # ADK Runner 需要 parts 屬性


async def test_agent():
    """測試 Agent 基本功能"""
    print("=" * 60)
    print("本地 Qwen3 Agent 測試")
    print("=" * 60)
    print()
    
    print("建立 Agent...")
    try:
        agent = create_qwen3_agent()
        print(f"✓ Agent 建立成功: {agent.name}")
        print()
        
        session_service = InMemorySessionService()
        app_name = "test_agents"
        
        # 創建一個測試 session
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
        
        # 測試問題
        test_questions = [
            "你好，請簡單介紹一下你自己",
            "1+1等於多少？",
        ]
        
        for i, question in enumerate(test_questions, 1):
            print(f"\n{'=' * 60}")
            print(f"測試 {i}/{len(test_questions)}")
            print(f"{'=' * 60}")
            print(f"問題: {question}")
            print("-" * 60)
            print("回答: ", end="", flush=True)
            
            try:
                response_text = ""
                event_count = 0
                async for event in runner.run_async(
                    user_id="test_user",
                    session_id=session_id,
                    new_message=_TestMessage(role="user", content=question),
                ):
                    event_count += 1
                    
                    # 處理事件中的 parts
                    if hasattr(event, "parts") and event.parts:
                        for part in event.parts:
                            # 檢查 part 的屬性
                            part_text = None
                            is_thought = False
                            
                            # 嘗試不同的方式取得文字
                            if hasattr(part, "text"):
                                part_text = part.text
                            elif isinstance(part, dict) and "text" in part:
                                part_text = part["text"]
                            
                            # 檢查是否為 thought
                            if hasattr(part, "thought"):
                                is_thought = part.thought
                            elif isinstance(part, dict) and "thought" in part:
                                is_thought = part.get("thought", False)
                            
                            # 只顯示非 thought 的文字
                            if part_text and not is_thought:
                                print(part_text, end="", flush=True)
                                response_text += part_text
                    elif hasattr(event, "text") and event.text:
                        print(event.text, end="", flush=True)
                        response_text += event.text
                
                print()  # 換行
                if event_count == 0:
                    print("[警告] 沒有任何事件被產生")
                elif not response_text.strip():
                    print(f"[警告] 收到 {event_count} 個事件，但沒有文字回應")
                else:
                    print(f"\n[成功] 收到回應（{len(response_text)} 字元）")
                    
            except Exception as e:
                print(f"\n[錯誤] 測試失敗: {e}")
                import traceback
                traceback.print_exc()
            
            print()
        
        print("=" * 60)
        print("測試完成！")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"✗ Agent 建立失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_agent())
    sys.exit(0 if success else 1)

