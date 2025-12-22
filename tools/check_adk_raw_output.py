"""檢查 Google ADK 中模型的原始輸出

這個工具用於查看在 Google ADK 環境下，模型回應的原始格式，
幫助識別思考過程在回應中的位置和格式。
"""
import asyncio
import os
import sys
from pathlib import Path
from typing import Optional

# 添加專案根目錄到 Python 路徑
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from qwen3_agent.config import (
    OLLAMA_MODEL_NAME,
    LOCAL_OLLAMA_URL,
    QWEN3_INSTRUCTION,
    AGENT_NAME,
    AGENT_DESCRIPTION,
)


def capture_raw_output_callback(
    callback_context: CallbackContext,
    llm_response: LlmResponse
) -> Optional[LlmResponse]:
    """捕獲並顯示模型的原始輸出（不過濾，只用於檢查）
    
    這個 callback 用於查看模型的最原始輸出，不進行任何過濾。
    所有資訊都會被輸出到控制台。
    """
    print("\n" + "=" * 80)
    print("【原始輸出檢查 - after_model_callback】")
    print("=" * 80)
    
    if not llm_response:
        print("⚠️  llm_response 為 None")
        return None
    
    # 檢查 llm_response 的結構
    print(f"\n【llm_response 類型】: {type(llm_response)}")
    print(f"【llm_response 屬性】: {dir(llm_response)}")
    
    # 檢查 content
    if not hasattr(llm_response, 'content') or not llm_response.content:
        print("⚠️  llm_response.content 不存在或為 None")
        return None
    
    print(f"\n【content 類型】: {type(llm_response.content)}")
    print(f"【content 屬性】: {dir(llm_response.content)}")
    
    # 提取文字內容
    text_content = None
    
    # 優先檢查 content.parts（標準結構）
    if hasattr(llm_response.content, 'parts') and llm_response.content.parts:
        print(f"\n【parts 數量】: {len(llm_response.content.parts)}")
        
        text_parts = []
        for i, part in enumerate(llm_response.content.parts):
            print(f"\n【Part {i}】")
            print(f"  類型: {type(part)}")
            print(f"  屬性: {dir(part)}")
            
            if hasattr(part, 'text') and part.text:
                print(f"  文字內容: {part.text[:200]}..." if len(part.text) > 200 else f"  文字內容: {part.text}")
                text_parts.append(part.text)
            else:
                print(f"  無 text 屬性或 text 為空")
                # 嘗試直接轉為字符串
                print(f"  字符串表示: {str(part)[:200]}")
        
        if text_parts:
            text_content = ''.join(text_parts)
    
    # 如果沒有找到文字，檢查 content.text（備用方式）
    if not text_content and hasattr(llm_response.content, 'text'):
        text_content = llm_response.content.text
        print(f"\n【使用 content.text】")
    
    # 顯示完整內容
    if text_content:
        print(f"\n【完整原始回應內容】")
        print("-" * 80)
        print(text_content)
        print("-" * 80)
        print(f"\n【內容長度】: {len(text_content)} 字元")
        print(f"【內容行數】: {len(text_content.splitlines())} 行")
        
        # 檢查是否有思考標籤
        tags_to_check = [
            ("<think>", "</think>"),
            ("<thought>", "</thought>"),
            ("<reasoning>", "</reasoning>"),
            ("<thinking>", "</thinking>"),
        ]
        
        print(f"\n【標籤檢查】")
        found_tags = False
        for open_tag, close_tag in tags_to_check:
            has_open = open_tag in text_content
            has_close = close_tag in text_content
            if has_open or has_close:
                found_tags = True
                print(f"  發現標籤: {open_tag}...{close_tag}")
                # 顯示標籤位置和附近內容
                if has_open:
                    idx = text_content.find(open_tag)
                    snippet_start = max(0, idx - 50)
                    snippet_end = min(len(text_content), idx + 200)
                    snippet = text_content[snippet_start:snippet_end]
                    print(f"    位置: {idx}")
                    print(f"    附近內容: ...{snippet}...")
        
        if not found_tags:
            print("  未發現任何思考標籤")
        
        # 檢查思考過程的文字指示詞
        thinking_indicators = [
            "好的，",
            "用戶問",
            "我需要",
            "讓我思考",
            "根據",
            "針對",
            "讓我來",
        ]
        
        print(f"\n【思考過程文字檢查】")
        found_indicators = []
        for indicator in thinking_indicators:
            if indicator in text_content:
                found_indicators.append(indicator)
                idx = text_content.find(indicator)
                snippet_start = max(0, idx - 30)
                snippet_end = min(len(text_content), idx + 80)
                snippet = text_content[snippet_start:snippet_end]
                print(f"  發現 '{indicator}': ...{snippet}...")
        
        if not found_indicators:
            print("  未發現明顯的思考過程文字指示詞")
    
    else:
        print("\n⚠️  未找到任何文字內容")
    
    print("\n" + "=" * 80 + "\n")
    
    # 返回 None 表示不修改回應，讓原始回應通過
    return None


def create_test_agent() -> Agent:
    """創建測試用的 Agent（使用捕獲原始輸出的 callback）"""
    ollama_url = os.getenv("LOCAL_OLLAMA_URL", LOCAL_OLLAMA_URL)
    model_name = os.getenv("OLLAMA_MODEL_NAME", OLLAMA_MODEL_NAME)
    
    os.environ["OLLAMA_API_BASE"] = ollama_url
    
    model = LiteLlm(
        model=f"ollama_chat/{model_name}",
        api_base=ollama_url,
        timeout=300,
        temperature=0.3,
        max_tokens=None,
    )
    
    return Agent(
        name=AGENT_NAME,
        model=model,
        instruction=QWEN3_INSTRUCTION,
        description=AGENT_DESCRIPTION,
        tools=[],
        after_model_callback=capture_raw_output_callback,  # 使用捕獲原始輸出的 callback
    )


class _CliMessage:
    """簡單的 Message 物件，只給本地 CLI 測試用"""
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
        self.text = content
        self.parts = [{"text": content}]


async def main():
    """主函數：測試並顯示原始輸出"""
    print("=" * 80)
    print("Google ADK 原始輸出檢查工具")
    print("=" * 80)
    print()
    print("這個工具會顯示模型在 ADK 環境下的原始輸出，包括：")
    print("  - llm_response 的完整結構")
    print("  - content.parts 的詳細資訊")
    print("  - 原始回應內容")
    print("  - 思考標籤檢查")
    print("  - 思考過程文字檢查")
    print()
    print("使用方式：輸入問題，工具會顯示完整的原始輸出資訊")
    print("輸入 quit / exit 離開")
    print("-" * 80)
    print()
    
    agent = create_test_agent()
    session_service = InMemorySessionService()
    app_name = "raw_output_test"
    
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
    
    # 測試問題列表
    test_questions = [
        "妳是誰",
        "什麼是人工智慧",
    ]
    
    print("【開始測試】\n")
    
    for question in test_questions:
        print(f"\n{'#' * 80}")
        print(f"測試問題: {question}")
        print('#' * 80)
        print()
        
        response_parts = []
        
        async for event in runner.run_async(
            user_id="test_user",
            session_id=session_id,
            new_message=_CliMessage(role="user", content=question),
        ):
            # 收集回應片段（用於最終顯示）
            if hasattr(event, "content") and event.content:
                if hasattr(event.content, "parts"):
                    for part in event.content.parts:
                        if hasattr(part, "text") and part.text:
                            response_parts.append(part.text)
            elif hasattr(event, "parts") and event.parts:
                for part in event.parts:
                    if hasattr(part, "text") and part.text:
                        response_parts.append(part.text)
            elif hasattr(event, "text") and event.text:
                response_parts.append(event.text)
        
        # 顯示最終組合的回應
        final_response = "".join(response_parts)
        print(f"\n【最終回應（用戶看到的）】")
        print("-" * 80)
        print(final_response)
        print("-" * 80)
        print()
    
    print("\n【測試完成】")
    print("\n請查看上方的【原始輸出檢查】區塊，了解模型的原始輸出格式")
    print("根據這些資訊，您可以調整 filter_thinking_process 函數來正確過濾思考過程")


if __name__ == "__main__":
    asyncio.run(main())

