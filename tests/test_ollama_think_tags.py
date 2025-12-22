"""測試 Ollama Qwen3 實際使用的 think 標籤格式"""
import json
import os
import ssl
import sys
from pathlib import Path
import urllib.request

# 添加專案根目錄到 Python 路徑
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from qwen3_agent.agent import filter_thinking_process


def call_ollama_chat(prompt: str) -> str:
    """
    直接呼叫本機 Ollama /api/chat，回傳原始 content 字串。

    - 使用環境變數 LOCAL_OLLAMA_URL（預設 http://localhost:11434）
    - 使用環境變數 OLLAMA_MODEL_NAME（預設 qwen3:1.7b）
    - stream=False，一次拿到完整回應
    """
    base_url = os.getenv("LOCAL_OLLAMA_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_NAME", "qwen3:1.7b")

    url = base_url.rstrip("/") + "/api/chat"

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        # 如果 Ollama 支援 thinking 選項，可以在這裡開啟
        # "options": {"thinking": {"enabled": True}},
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    # 如果是 https（例如經過 ngrok），關閉證書驗證避免本機測試失敗
    context = None
    if url.startswith("https://"):
        context = ssl._create_unverified_context()

    with urllib.request.urlopen(req, timeout=300, context=context) as resp:
        body = resp.read().decode("utf-8", errors="ignore")

    try:
        j = json.loads(body)
    except json.JSONDecodeError:
        print("[警告] 無法解析 JSON，原始回應：")
        print(body)
        return body

    message = j.get("message") or {}
    content = message.get("content", "")

    print("=== Ollama 原始回應 content ===")
    print(content)
    print("================================\n")

    return content


def main() -> None:
    """測試 Ollama 實際輸出的 think 標籤格式"""
    # 測試 1: 簡單問題
    print("=" * 60)
    print("測試 1: 簡單問題")
    print("=" * 60)
    prompt1 = "請簡短介紹一下你自己，方便我確認 <think> 標籤格式。"
    print(f"送出提示詞: {prompt1}\n")
    raw_content1 = call_ollama_chat(prompt1)
    
    # 測試 2: 複雜問題（更可能出現思考過程）
    print("=" * 60)
    print("測試 2: 複雜問題（可能出現思考過程）")
    print("=" * 60)
    prompt2 = "解釋一下人工智慧、機器學習和深度學習的關係和差異"
    print(f"送出提示詞: {prompt2}\n")
    raw_content2 = call_ollama_chat(prompt2)
    
    # 檢查兩個回應
    for i, (prompt, raw_content) in enumerate([(prompt1, raw_content1), (prompt2, raw_content2)], 1):
        print(f"\n{'=' * 60}")
        print(f"測試 {i} 結果分析")
        print("=" * 60)
        
        # 檢查各種可能的標籤格式
        tags_to_check = [
            "<think>",
            "</think>",
            "<think>",
            "</think>",
            "<thought>",
            "</thought>",
            "<reasoning>",
            "</reasoning>",
        ]
        
        print("標籤檢查結果:")
        found_tags = []
        for tag in tags_to_check:
            found = tag in raw_content
            if found:
                found_tags.append(tag)
            print(f"  包含 '{tag}': {found}")
        
        # 檢查是否有思考過程的文字指示詞
        thinking_indicators = [
            "首先",
            "我需要",
            "讓我思考",
            "根據",
            "針對這個問題",
            "讓我來",
        ]
        
        print("\n思考過程文字檢查:")
        found_indicators = []
        for indicator in thinking_indicators:
            if indicator in raw_content:
                found_indicators.append(indicator)
                # 找出出現位置附近的一段文字
                idx = raw_content.find(indicator)
                snippet = raw_content[max(0, idx-20):idx+50]
                print(f"  找到 '{indicator}': ...{snippet}...")
        
        # 應用過濾函數
        filtered = filter_thinking_process(raw_content)
        print(f"\n過濾後的內容:")
        print(filtered[:200] + ("..." if len(filtered) > 200 else ""))
        
        if raw_content != filtered:
            print("\n✅ 過濾函數已修改內容")
        else:
            print("\n⚠️  過濾函數未修改內容")
    
    # 使用測試 2 的結果作為主要分析
    raw_content = raw_content2

    # 檢查各種可能的標籤格式
    tags_to_check = [
        "<think>",
        "</think>",
        "<think>",
        "</think>",
        "<thought>",
        "</thought>",
        "<reasoning>",
        "</reasoning>",
        "<thinking>",
        "</thinking>",
    ]

    print("=== 標籤檢查結果 ===")
    for tag in tags_to_check:
        found = tag in raw_content
        print(f"包含 '{tag}': {found}")
    print()

    # 應用過濾函數
    filtered = filter_thinking_process(raw_content)
    print("=== 過濾後的內容 (filter_thinking_process) ===")
    print(filtered)
    print("============================================\n")

    # 檢查過濾效果
    if raw_content != filtered:
        print("✅ 過濾函數已修改內容")
    else:
        print("⚠️  過濾函數未修改內容（可能沒有找到標籤）")
    print()


if __name__ == "__main__":
    main()

