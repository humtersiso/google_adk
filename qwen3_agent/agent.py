"""Qwen3 本地模型 Agent（Ollama + ADK）

支援部署到 Google Agent Engine，透過 LiteLLM 連接地端 Ollama 模型。
"""
import asyncio
import os
import sys
from pathlib import Path

try:
    from .config import OLLAMA_MODEL_NAME, LOCAL_OLLAMA_URL, QWEN3_INSTRUCTION, AGENT_NAME, AGENT_DESCRIPTION
except ImportError:
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))
    from qwen3_agent.config import (
        OLLAMA_MODEL_NAME,
        LOCAL_OLLAMA_URL,
        QWEN3_INSTRUCTION,
        AGENT_NAME,
        AGENT_DESCRIPTION,
    )

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService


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
    model = LiteLlm(
        model=f"ollama_chat/{model_name}",
        api_base=ollama_url,  # 透過 VPN 或公網訪問地端 Ollama
        timeout=300,  # 5 分鐘超時，適合較長的推理
    )

    return Agent(
        name=AGENT_NAME,
        model=model,
        instruction=QWEN3_INSTRUCTION,
        description=AGENT_DESCRIPTION,
        tools=[],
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
                                # 只顯示非 thought 的文字
                                if not (hasattr(part, "thought") and part.thought):
                                    print(part.text, end="", flush=True)
                
                # 也檢查直接 parts 屬性
                elif hasattr(event, "parts") and event.parts:
                    for part in event.parts:
                        if hasattr(part, "text") and part.text:
                            if not (hasattr(part, "thought") and part.thought):
                                print(part.text, end="", flush=True)
                
                # 最後檢查 text 屬性
                elif hasattr(event, "text") and event.text:
                    print(event.text, end="", flush=True)
            print("\n" + "-" * 60 + "\n")
        except KeyboardInterrupt:
            print("\n\n中斷，bye")
            break


if __name__ == "__main__":
    asyncio.run(main())


