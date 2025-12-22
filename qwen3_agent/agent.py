"""Qwen3 本地模型 Agent（Ollama + ADK）

支援部署到 Google Agent Engine，透過 LiteLLM 連接地端 Ollama 模型。
"""
import asyncio
import os
import re
import sys
from pathlib import Path

try:
    from .config import (
        OLLAMA_MODEL_NAME, 
        LOCAL_OLLAMA_URL, 
        QWEN3_INSTRUCTION, 
        AGENT_NAME, 
        AGENT_DESCRIPTION,
        THINKING_INDICATORS,
        THINKING_KEYWORD_PATTERNS,
    )
    from .json_schema_models import AnswerResponse, DEFAULT_ANSWER_SCHEMA
    from .json_response_parser import parse_json_response
except ImportError:
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))
    from qwen3_agent.config import (
        OLLAMA_MODEL_NAME,
        LOCAL_OLLAMA_URL,
        QWEN3_INSTRUCTION,
        AGENT_NAME,
        AGENT_DESCRIPTION,
        THINKING_INDICATORS,
        THINKING_KEYWORD_PATTERNS,
    )
    from qwen3_agent.json_schema_models import AnswerResponse, DEFAULT_ANSWER_SCHEMA
    from qwen3_agent.json_response_parser import parse_json_response

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from typing import Optional


def filter_thinking_process(text: str) -> str:
    """過濾掉思考過程，只保留最終回答內容（方法一：只移除標籤）
    
    根據 Ollama 文檔和測試結果（https://docs.ollama.com/capabilities/structured-outputs）：
    - Qwen3 在 Ollama 中使用 <think>...</think> 標籤包裹思考過程
    - 思考內容在標籤內，最終回答在標籤外
    - 解析時應該移除標籤及其內容，只保留標籤外的文本
    
    本函數只移除思考標籤及其內容，不進行其他文字處理。
    這是因為 Qwen3 模型會將思考過程放在標籤內，只要移除標籤即可。
    """
    if not text:
        return text
    
    import re
    
    # 移除所有思考標籤及其內容（方法一：只移除標籤）
    # 根據 Qwen3 官方文檔：https://qwenlm.github.io/blog/qwen3/
    # Qwen3 使用 <think>...</think> 標籤包裹思考過程
    # 使用 DOTALL 標誌以匹配跨行的內容，使用非貪婪匹配
    think_tag_patterns = [
        r'<think>.*?</think>',  # 測試結果顯示有效的格式（與測試腳本方法一一致）
        r'<thought>.*?</thought>',  # 其他常見格式
        r'<reasoning>.*?</reasoning>',  # 其他常見格式
        r'<thinking>.*?</thinking>',  # 其他常見格式
    ]
    
    # 移除所有思考標籤及其內容
    for pattern in think_tag_patterns:
        text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # 移除空的標籤對（防止殘留）
    text = re.sub(r'<(?:think|thought|reasoning|thinking)>\s*</(?:think|thought|reasoning|thinking)>', '', text, flags=re.IGNORECASE)
    
    # 清理多餘空白（標籤移除後可能產生連續空白）
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 如果移除後為空，表示整個回應都是思考過程
    if not text:
        return ""
    
    # 返回清理後的文本（即答案部分）
    return text


def after_model_json_callback(
    callback_context: CallbackContext, 
    llm_response: LlmResponse
) -> Optional[LlmResponse]:
    """After Model Callback: 解析 JSON 格式回應，提取 answer 字段
    
    這個 callback 會在模型生成回應後被調用，用於解析 JSON 格式的回應，
    提取 answer 字段作為最終答案。
    
    如果 JSON 解析失敗，會回退到原有的過濾方式。
    
    根據 ADK 文檔最佳實踐：
    - https://google.github.io/adk-docs/callbacks/types-of-callbacks/
    - https://google.github.io/adk-docs/callbacks/design-patterns-and-best-practices/
    
    實現遵循文檔規範：
    1. 驗證輸入：檢查 llm_response 和 content 是否存在
    2. 提取文字：從 LlmResponse.content.parts 提取所有文字內容
    3. JSON 解析：嘗試解析 JSON 並提取 answer 字段
    4. 回退機制：如果 JSON 解析失敗，使用原有的過濾方式
    5. 構建回應：創建新的 LlmResponse 包含最終答案
    6. 返回替換：返回修改後的 LlmResponse 替換原始回應，或返回 None 使用原始回應
    
    最佳實踐：
    - 保持 callback 簡潔高效
    - 正確處理異常，避免影響 Agent 正常運行
    - 確保返回的 LlmResponse 結構正確
    - 提供回退機制確保穩定性
    
    Args:
        callback_context: 回調上下文，包含 agent 資訊、狀態等
        llm_response: 模型的原始回應
    
    Returns:
        修改後的 LlmResponse（已解析 JSON 或過濾思考過程），如果返回 None 則使用原始回應
    """
    # 輸入驗證 - 確保 llm_response 和 content 存在
    if not llm_response:
        return None
    
    if not hasattr(llm_response, 'content') or not llm_response.content:
        return None
    
    # 提取文字內容 - 嚴格按照 ADK 文檔的結構
    text_content = None
    
    # 優先檢查 content.parts（標準結構）
    if hasattr(llm_response.content, 'parts') and llm_response.content.parts:
        # 收集所有文字部分
        text_parts = []
        for part in llm_response.content.parts:
            if hasattr(part, 'text') and part.text:
                text_parts.append(part.text)
        
        if text_parts:
            text_content = ''.join(text_parts)
    
    # 如果沒有找到文字，檢查 content.text（備用方式）
    if not text_content and hasattr(llm_response.content, 'text'):
        text_content = llm_response.content.text
    
    # 如果沒有文字內容，返回 None（使用原始回應）
    if not text_content:
        return None
    
    # ========== 優先嘗試 JSON 解析 ==========
    # 嘗試解析 JSON 格式的回應（如果使用 Structured Outputs）
    answer_text = parse_json_response(text_content)
    
    if answer_text:
        # JSON 解析成功，使用解析後的答案
        final_text = answer_text
    else:
        # JSON 解析失敗，回退到原有的過濾方式
        final_text = filter_thinking_process(text_content)
    
    # 如果最終文字為空，返回原始回應（至少有一些內容）
    if not final_text or not final_text.strip():
        return None
    
    # 如果最終文字與原文字完全相同，也返回 None（避免不必要的對象創建）
    if final_text == text_content:
        return None
    
    # 必須返回修改後的 LlmResponse 來替換原始回應（根據 ADK 文檔）
    
    # 創建修改後的回應
    # 根據 ADK 文檔：返回修改後的 LlmResponse 會替換原始回應
    try:
        from google.genai.types import Content, Part
        
        # 創建新的 part 包含最終答案文字
        new_part = Part(text=final_text)
        
        # 創建新的 content，保留原有的 role
        content_role = getattr(llm_response.content, 'role', 'model')
        new_content = Content(
            parts=[new_part],
            role=content_role
        )
        
        # 創建新的 LlmResponse（根據 ADK 文檔規範）
        new_response = LlmResponse(content=new_content)
        return new_response
        
    except Exception as e:
        # 如果構造失敗，嘗試使用 model_copy（深拷貝）方法
        try:
            if hasattr(llm_response, 'model_copy'):
                # 使用深拷貝確保不影響原始對象
                new_response = llm_response.model_copy(deep=True)
                
                # 更新 content 的 parts
                if hasattr(new_response.content, 'parts') and new_response.content.parts:
                    # 創建新的 parts 列表
                    from google.genai.types import Part
                    new_parts = []
                    for part in new_response.content.parts:
                        if hasattr(part, 'text') and part.text:
                            # 創建新的 part 包含最終答案文字
                            new_parts.append(Part(text=final_text))
                            break  # 只替換第一個文字 part
                        else:
                            new_parts.append(part)
                    
                    # 如果沒有找到文字 part，添加一個新的
                    if not any(hasattr(p, 'text') and p.text for p in new_parts):
                        new_parts.append(Part(text=final_text))
                    
                    # 更新 content 的 parts
                    if hasattr(new_response.content, 'model_copy'):
                        new_response.content = new_response.content.model_copy(update={'parts': new_parts})
                    else:
                        # 如果 content 不支持 model_copy，嘗試直接修改
                        new_response.content.parts = new_parts
                    
                    return new_response
        except Exception as copy_error:
            # 如果都失敗，記錄錯誤但返回 None（使用原始回應）
            # 這樣至少 Agent 還能正常工作，只是沒有過濾
            import sys
            print(f"[警告] 過濾思考過程時發生錯誤: {copy_error}", file=sys.stderr)
            return None
        
        # 如果所有方法都失敗，返回 None（使用原始回應）
        import sys
        print(f"[警告] 過濾思考過程時發生錯誤: {e}", file=sys.stderr)
        return None


class _CliMessage:
    """簡單的 Message 物件，只給本地 CLI 測試用。

    ADK Runner 在執行時會檢查 new_message.role，並可能使用 text / content。
    """

    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
        self.text = content
        self.parts = [{"text": content}]  # ADK Runner 需要 parts 屬性


def create_qwen3_agent() -> Agent:
    """建立使用本地 Qwen3 模型的 Agent（透過 Ollama，支援自定義端點）
    
    支援部署到 Google Agent Engine：
    - 環境變數 LOCAL_OLLAMA_URL 可在部署時設定
    - 環境變數 OLLAMA_MODEL_NAME 可在部署時設定
    - 使用 LiteLLM 的 ollama_chat provider 連接地端模型
    
    根據 ADK 文件建議，需要設置 OLLAMA_API_BASE 環境變數，
    因為 LiteLLM v1.65.5+ 在完成後會調用其他 API，依賴環境變數而非參數。
    """
    # 從環境變數或配置讀取（部署到 Agent Engine 時優先使用環境變數）
    ollama_url = os.getenv("LOCAL_OLLAMA_URL", LOCAL_OLLAMA_URL)
    model_name = os.getenv("OLLAMA_MODEL_NAME", OLLAMA_MODEL_NAME)
    
    # 設置 OLLAMA_API_BASE 環境變數（LiteLLM 需要）
    # 這確保 LiteLLM 在所有操作中都能正確連接到 Ollama 服務器
    os.environ["OLLAMA_API_BASE"] = ollama_url
    
    # 使用 LiteLLM 的 ollama_chat provider 連接地端 Ollama
    # 重要：使用 ollama_chat 而非 ollama，避免無限工具調用循環
    # 格式：ollama_chat/{model_name}
    # 使用 JSON Structured Outputs 來避免思考過程混入輸出
    # 
    # 根據 Ollama 文檔：https://docs.ollama.com/capabilities/structured-outputs
    # 可以使用 format 參數強制模型輸出 JSON 格式
    # 嘗試通過 extra_body 傳遞 format 參數給 Ollama
    try:
        # 嘗試使用 extra_body 傳遞 format 參數
        # 如果 LiteLLM 支援，這會讓 Ollama 強制 JSON 輸出
        model = LiteLlm(
            model=f"ollama_chat/{model_name}",
            api_base=ollama_url,
            timeout=300,
            temperature=0.3,
            max_tokens=None,
            extra_body={"format": DEFAULT_ANSWER_SCHEMA},  # 嘗試傳遞 JSON schema
        )
    except TypeError:
        # 如果 extra_body 不被支援，使用基本配置
        # 回退到 callback 中的 JSON 解析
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
        after_model_callback=after_model_json_callback,  # 使用 JSON 解析 callback（帶回退機制）
    )


root_agent = create_qwen3_agent()


async def main():
    print("=" * 60)
    print("Qwen3 本地模型 Agent (Ollama)")
    print("=" * 60)
    print()
    
    # 顯示實際使用的配置（優先環境變數）
    model_name = os.getenv("OLLAMA_MODEL_NAME", OLLAMA_MODEL_NAME)
    ollama_url = os.getenv("LOCAL_OLLAMA_URL", LOCAL_OLLAMA_URL)
    
    print(f"使用模型：{model_name}")
    print(f"地端端點：{ollama_url}")
    print("請確認：")
    print("  1. 已安裝 Ollama 並啟動服務")
    print("  2. 已執行：ollama pull qwen3:1.7b（或對應模型）")
    print("  3. 地端端點可以從 GCP 訪問（VPN 或公網 IP）")
    print("輸入 quit / exit 離開")
    print("-" * 60)
    print()

    agent = create_qwen3_agent()
    session_service = InMemorySessionService()
    app_name = "qwen3_cli"
    
    # 創建 session
    session_id = "cli_session"
    await session_service.create_session(
        app_name=app_name,
        user_id="cli_user",
        session_id=session_id,
    )
    
    runner = Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service,
    )

    while True:
        try:
            user_input = input("您：").strip()
            if not user_input:
                continue
            if user_input.lower() in ["quit", "exit", "退出", "結束"]:
                print("\n再見！")
                break

            print("\nQwen3 正在思考...\n")
            
            # 收集所有回應片段
            response_parts = []
            
            async for event in runner.run_async(
                user_id="cli_user",
                session_id=session_id,
                new_message=_CliMessage(role="user", content=user_input),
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
                elif hasattr(event, "parts") and event.parts:
                    for part in event.parts:
                        if hasattr(part, "text") and part.text:
                            if not (hasattr(part, "thought") and part.thought):
                                response_parts.append(part.text)
                
                # 最後檢查 text 屬性
                elif hasattr(event, "text") and event.text:
                    response_parts.append(event.text)
            
            # 組合所有回應片段
            full_response = "".join(response_parts)
            
            # 暫時不使用備份過濾機制，直接使用最原始回應
            # 如果需要過濾，可以取消下面的註解並啟用過濾邏輯
            filtered_response = full_response  # 暫時返回原始內容
            
            if False and full_response:  # 暫時關閉過濾
                # 第一次過濾：移除思考過程
                filtered_response = filter_thinking_process(full_response)
                
                # 第二次檢查：如果仍有思考過程特徵，再次過濾
                # 檢查是否還包含常見的思考過程開頭
                # 使用配置文件中定義的思考過程指示詞
                thinking_indicators = THINKING_INDICATORS
                
                # 如果過濾後仍有思考過程開頭，進行額外清理
                needs_recleaning = False
                for indicator in thinking_indicators:
                    if filtered_response.strip().startswith(indicator):
                        needs_recleaning = True
                        break
                
                if needs_recleaning:
                    # 進行額外的清理：找到第一個實際內容的句子
                    sentences = re.split(r'([。！？])', filtered_response)
                    cleaned_parts = []
                    found_actual_content = False
                    
                    for i, sentence in enumerate(sentences):
                        sentence_trimmed = sentence.strip()
                        if not sentence_trimmed:
                            continue
                        
                        # 檢查是否為實際內容（不是思考過程）
                        is_thinking = any(sentence_trimmed.startswith(ind) for ind in thinking_indicators)
                        
                        if found_actual_content:
                            # 如果已經找到實際內容，後續所有內容都保留
                            cleaned_parts.append(sentence)
                        elif not is_thinking:
                            # 如果不是思考過程，這就是要保留的內容
                            cleaned_parts.append(sentence)
                            found_actual_content = True
                        else:
                            # 如果是思考過程，檢查是否包含答案模式
                            answer_patterns = [r'我是[^。]*', r'答案是[^。]*', r'[^，。]*是[^。]*']
                            for pattern in answer_patterns:
                                match = re.search(pattern, sentence_trimmed)
                                if match:
                                    # 找到答案模式，從答案位置開始保留
                                    cleaned_parts.append(sentence_trimmed[match.start():])
                                    found_actual_content = True
                                    break
                    
                    if cleaned_parts:
                        filtered_response = ''.join(cleaned_parts).strip()
                        # 移除開頭多餘的標點
                        filtered_response = filtered_response.lstrip('。，、 \t\n\r')
                
                # 最終驗證：確保回應不為空
                if filtered_response.strip():
                    print(filtered_response)
                else:
                    # 如果過濾後為空，使用原始回應（至少有一些內容）
                    print(full_response[:100] + "..." if len(full_response) > 100 else full_response)
            else:
                print("（沒有收到回應）")
            print("\n" + "-" * 60 + "\n")
        except KeyboardInterrupt:
            print("\n\n中斷，bye")
            break


if __name__ == "__main__":
    asyncio.run(main())


