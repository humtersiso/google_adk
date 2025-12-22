"""測試原始回應 - 查看過濾前的完整內容"""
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
    """直接呼叫本機 Ollama /api/chat，回傳原始 content 字串"""
    base_url = os.getenv("LOCAL_OLLAMA_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_NAME", "qwen3:1.7b")

    url = base_url.rstrip("/") + "/api/chat"

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt},
        ],
        "stream": False,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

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

    return content


def main() -> None:
    """測試原始回應"""
    prompt = "妳是誰"
    print("=" * 80)
    print(f"問題: {prompt}")
    print("=" * 80)
    print()
    
    # 獲取原始回應
    raw_content = call_ollama_chat(prompt)
    
    print("【最原始的回應】（未經過濾）")
    print("-" * 80)
    print(raw_content)
    print("-" * 80)
    print()
    
    # 顯示回應的詳細資訊
    print("【回應資訊】")
    print(f"  長度: {len(raw_content)} 字元")
    print(f"  行數: {len(raw_content.splitlines())} 行")
    print()
    
    # 檢查是否有標籤
    tags_to_check = [
        ("<think>", "</think>"),
        ("<think>", "</think>"),
        ("<thought>", "</thought>"),
        ("<reasoning>", "</reasoning>"),
    ]
    
    print("【標籤檢查】")
    found_tags = False
    for open_tag, close_tag in tags_to_check:
        has_open = open_tag in raw_content
        has_close = close_tag in raw_content
        if has_open or has_close:
            found_tags = True
            print(f"  {open_tag}...{close_tag}: 發現！")
            # 顯示標籤附近的內容
            if has_open:
                idx = raw_content.find(open_tag)
                snippet = raw_content[max(0, idx-30):idx+100]
                print(f"    位置: {idx}, 附近內容: ...{snippet}...")
    
    if not found_tags:
        print("  未發現任何思考標籤")
    print()
    
    # 檢查是否有思考過程的文字指示詞
    thinking_indicators = [
        "首先",
        "我需要",
        "讓我思考",
        "根據",
        "針對",
        "讓我來",
        "好的，",
        "用戶問",
    ]
    
    print("【思考過程文字檢查】")
    found_indicators = []
    for indicator in thinking_indicators:
        if indicator in raw_content:
            found_indicators.append(indicator)
            idx = raw_content.find(indicator)
            snippet = raw_content[max(0, idx-20):idx+50]
            print(f"  發現 '{indicator}': ...{snippet}...")
    
    if not found_indicators:
        print("  未發現明顯的思考過程文字指示詞")
    print()
    
    # 應用過濾函數
    print("=" * 80)
    print("【過濾後的回應】（經過 filter_thinking_process）")
    print("-" * 80)
    filtered_content = filter_thinking_process(raw_content)
    print(filtered_content)
    print("-" * 80)
    print()
    
    # 對比
    print("【對比】")
    if raw_content == filtered_content:
        print("  ⚠️  原始回應和過濾後的回應完全相同")
        print("      （可能沒有思考過程，或過濾函數未找到需要過濾的內容）")
    else:
        print("  ✅ 過濾函數已修改內容")
        print(f"  原始長度: {len(raw_content)} 字元")
        print(f"  過濾後長度: {len(filtered_content)} 字元")
        print(f"  差異: {len(raw_content) - len(filtered_content)} 字元")
    print()


if __name__ == "__main__":
    main()

