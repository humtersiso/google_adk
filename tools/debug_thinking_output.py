"""調試工具：檢查模型實際輸出的思考過程格式

這個工具用於檢查模型實際輸出的格式，幫助確定過濾邏輯是否需要調整。
"""
import asyncio
import os
import sys
from pathlib import Path

# 添加專案根目錄到 Python 路徑
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from qwen3_agent.agent import create_qwen3_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService


class _CliMessage:
    """簡單的 Message 物件"""
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
        self.text = content
        self.parts = [{"text": content}]


async def debug_output():
    """檢查模型實際輸出的格式"""
    print("=" * 80)
    print("Qwen3 模型輸出格式檢查工具")
    print("=" * 80)
    print()
    
    agent = create_qwen3_agent()
    session_service = InMemorySessionService()
    app_name = "debug_test"
    
    session_id = "debug_session"
    await session_service.create_session(
        app_name=app_name,
        user_id="debug_user",
        session_id=session_id,
    )
    
    runner = Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service,
    )
    
    # 測試問題
    test_question = "妳是誰"
    print(f"測試問題: {test_question}")
    print()
    print("收集原始輸出...")
    print("-" * 80)
    
    # 收集所有回應片段
    response_parts = []
    
    async for event in runner.run_async(
        user_id="debug_user",
        session_id=session_id,
        new_message=_CliMessage(role="user", content=test_question),
    ):
        # 收集所有文字內容
        if hasattr(event, "content") and event.content:
            if hasattr(event.content, "parts"):
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        response_parts.append(part.text)
            elif hasattr(event.content, "text"):
                response_parts.append(event.content.text)
        elif hasattr(event, "parts") and event.parts:
            for part in event.parts:
                if hasattr(part, "text") and part.text:
                    response_parts.append(event.text)
        elif hasattr(event, "text") and event.text:
            response_parts.append(event.text)
    
    # 組合完整回應
    full_response = "".join(response_parts)
    
    print("\n【原始輸出（完整）】")
    print("=" * 80)
    try:
        print(repr(full_response))  # 使用 repr 顯示所有字符，包括特殊字符
    except UnicodeEncodeError:
        # Windows 編碼問題，使用安全編碼
        safe_repr = full_response.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
        print(safe_repr[:500] + "..." if len(safe_repr) > 500 else safe_repr)
    print("=" * 80)
    print()
    
    print("\n【原始輸出（可讀格式）】")
    print("=" * 80)
    try:
        print(full_response)
    except UnicodeEncodeError:
        safe_text = full_response.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
        print(safe_text[:500] + "..." if len(safe_text) > 500 else safe_text)
    print("=" * 80)
    print()
    
    # 檢查 JSON 格式
    print("\n【JSON 格式檢查】")
    print("-" * 80)
    
    try:
        import json
        from qwen3_agent.json_response_parser import parse_json_response
        
        # 嘗試解析 JSON
        json_answer = parse_json_response(full_response)
        
        if json_answer:
            print("✓ 成功解析 JSON 格式")
            print(f"  從 JSON 提取的 answer: {json_answer[:200]}..." if len(json_answer) > 200 else f"  從 JSON 提取的 answer: {json_answer}")
            
            # 嘗試解析完整 JSON 查看結構
            try:
                json_data = json.loads(full_response.strip().lstrip('```json').lstrip('```').rstrip('```'))
                print(f"  JSON 結構: {list(json_data.keys())}")
            except:
                pass
        else:
            print("✗ 不是有效的 JSON 格式（或 JSON 解析失敗）")
            print("  將回退到過濾方式")
            
            # 檢查是否包含 JSON 標記
            if full_response.strip().startswith('{') or full_response.strip().startswith('```json'):
                print("  但回應看起來像是 JSON 格式（可能格式不正確）")
    except Exception as e:
        print(f"JSON 檢查時發生錯誤: {e}")
    
    print()
    
    # 檢查標籤（回退機制）
    print("\n【標籤檢查（回退機制）】")
    print("-" * 80)
    tags_to_check = [
        ("<think>", "</think>"),
        ("<think>", "</think>"),
        ("<thought>", "</thought>"),
        ("<reasoning>", "</reasoning>"),
    ]
    
    found_tags = False
    for open_tag, close_tag in tags_to_check:
        has_open = open_tag in full_response
        has_close = close_tag in full_response
        if has_open or has_close:
            found_tags = True
            print(f"發現標籤: {open_tag}...{close_tag}")
        else:
            print(f"未發現: {open_tag}...{close_tag}")
    
    if not found_tags:
        print("未發現任何標籤格式的思考過程")
    
    print()
    
    # 測試過濾函數（回退機制）
    print("\n【過濾測試（回退機制）】")
    print("-" * 80)
    from qwen3_agent.agent import filter_thinking_process
    
    filtered = filter_thinking_process(full_response)
    
    print(f"原始長度: {len(full_response)} 字元")
    print(f"過濾後長度: {len(filtered)} 字元")
    print(f"差異: {len(full_response) - len(filtered)} 字元")
    print()
    
    if full_response != filtered:
        print("過濾函數已修改內容（回退機制）")
        print("\n【過濾後的輸出（回退機制）】")
        print("=" * 80)
        print(filtered)
        print("=" * 80)
    else:
        print("過濾函數未修改內容（可能沒有找到需要過濾的標籤）")
    
    print()


if __name__ == "__main__":
    asyncio.run(debug_output())

