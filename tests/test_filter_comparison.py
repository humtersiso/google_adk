"""比較不同過濾方法的效果

這個腳本會測試不同的過濾方法，並生成表格來比較結果。
"""
import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Tuple
from datetime import datetime

# 添加專案根目錄到 Python 路徑
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from qwen3_agent.agent import filter_thinking_process
from qwen3_agent.config import THINKING_INDICATORS

# 模擬測試數據（基於 Qwen3 實際輸出格式）
# 根據 Qwen3 官方文檔：https://qwenlm.github.io/blog/qwen3/
# Qwen3 使用 <think>...</think> 標籤包裹思考過程
MOCK_TEST_CASES = [
    {
        "input": "妳是誰",
        "output": "<think>好的，用戶問我「妳是誰」，我需要根據角色設定來回答。首先確認問題類型，這是一個關於身份介紹的問題。</think>我是 Qwen3，一個通用型 AI 助理。我可以協助回答問題、分析情況、提供建議和解決方案。",
    },
    {
        "input": "什麼是人工智慧",
        "output": "<think>根據您的問題，我需要先思考一下如何解釋人工智慧這個概念。讓我來解釋一下。</think>人工智慧（AI）是讓機器模擬人類智能的技術。核心原理包括機器學習、深度學習和自然語言處理。實際應用涵蓋語音助手、圖像識別、自動駕駛等領域。",
    },
    {
        "input": "Python 和 Java 的差異",
        "output": "<think>針對這個問題，我需要先整理一下兩種語言的特性。首先檢查它們的核心差異。</think>功能特性：Python 語法簡潔，適合快速開發和數據科學；Java 類型安全，適合大型企業應用。性能表現：Java 編譯型語言，執行效率較高；Python 解釋型語言，開發效率較高。",
    },
    {
        "input": "如何提升工作效率",
        "output": "<think>好的，用戶想要了解如何提升工作效率。讓我思考一下應該提供哪些建議。首先需要定義核心概念。</think>1. 時間管理：使用番茄工作法、設定優先級、避免多工處理。每天開始前列出 3 個最重要任務。2. 工具優化：善用生產力工具，減少重複性工作。",
    },
    {
        "input": "解釋機器學習",
        "output": "<think>我需要解釋機器學習這個概念。讓我先確認要從哪些角度來解釋。</think>機器學習是人工智慧的一個分支，透過演算法讓電腦從資料中學習模式和規律，不需要明確編程。主要分為監督學習、非監督學習和強化學習三大類。",
    },
    {
        "input": "測試無標籤但有思考過程",
        "output": "好的，用戶問我問題。我需要先思考一下。首先確認問題類型。機器學習是人工智慧的一個分支。",
    },
    {
        "input": "簡單問答測試",
        "output": "Python 是一種程式語言。",
    },
]


def call_ollama_direct(prompt: str) -> str:
    """直接呼叫本地 Ollama API（如果可用）"""
    try:
        import urllib.request
        import ssl
        
        base_url = os.getenv("LOCAL_OLLAMA_URL", "http://localhost:11434")
        
        # 如果是 ngrok URL，嘗試轉為本地
        if "ngrok" in base_url:
            base_url = "http://localhost:11434"
        
        url = base_url.rstrip("/") + "/api/chat"
        
        payload = {
            "model": os.getenv("OLLAMA_MODEL_NAME", "qwen3:1.7b"),
            "messages": [{"role": "user", "content": prompt}],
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
        
        with urllib.request.urlopen(req, timeout=30, context=context) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            j = json.loads(body)
            message = j.get("message") or {}
            return message.get("content", "")
    except Exception as e:
        print(f"[警告] 無法連接 Ollama: {e}", file=sys.stderr)
        return None


def test_filter_method_v1(text: str) -> str:
    """方法 1：只移除思考標籤（最基本的過濾）"""
    import re
    
    if not text:
        return text
    
    # 只移除標籤
    think_tag_patterns = [
        r'<think>.*?</think>',
        r'<thought>.*?</thought>',
        r'<reasoning>.*?</reasoning>',
        r'<thinking>.*?</thinking>',
    ]
    
    for pattern in think_tag_patterns:
        text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
    
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def test_filter_method_v2(text: str) -> str:
    """方法 2：移除標籤 + 移除開頭指示詞（當前實現的簡化版）"""
    import re
    
    if not text:
        return text
    
    # 移除標籤
    think_tag_patterns = [
        r'<think>.*?</think>',
        r'<thought>.*?</thought>',
        r'<reasoning>.*?</reasoning>',
        r'<thinking>.*?</thinking>',
    ]
    
    for pattern in think_tag_patterns:
        text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # 移除開頭指示詞
    thinking_indicators = sorted(THINKING_INDICATORS, key=len, reverse=True)
    changed = True
    while changed:
        changed = False
        text_stripped = text.strip()
        for indicator in thinking_indicators:
            if text_stripped.startswith(indicator):
                text = text_stripped[len(indicator):].strip()
                changed = True
                break
    
    text = re.sub(r'\s+', ' ', text).strip()
    text = text.lstrip('。，、 \t\n\r')
    return text


def test_filter_method_v3(text: str) -> str:
    """方法 3：完整過濾（使用 filter_thinking_process）"""
    return filter_thinking_process(text)


def safe_encode(text: str) -> str:
    """安全編碼文字，移除或替換無法編碼的字符"""
    if not text:
        return ""
    try:
        # 嘗試編碼為 UTF-8 再解碼，移除無法編碼的字符
        return text.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
    except:
        # 如果還是有問題，移除所有非 ASCII 字符（簡化處理）
        return ''.join(char for char in text if ord(char) < 128 or char.isprintable())


def format_cell(text: str, max_length: int = 100) -> str:
    """格式化表格單元格，限制長度並換行"""
    if not text:
        return "(空)"
    
    # 安全編碼
    text = safe_encode(text)
    
    if len(text) <= max_length:
        return text
    
    # 如果太長，截斷並加上省略號
    return text[:max_length - 3] + "..."


def print_comparison_table(test_cases: List[Dict[str, str]]):
    """打印比較表格"""
    
    # 收集所有結果
    results = []
    
    for i, test_case in enumerate(test_cases):
        input_text = test_case["input"]
        original_output = test_case["output"]
        
        # 應用不同的過濾方法
        filtered_v1 = test_filter_method_v1(original_output)
        filtered_v2 = test_filter_method_v2(original_output)
        filtered_v3 = test_filter_method_v3(original_output)
        
        results.append({
            "input": input_text,
            "original": original_output,
            "method_v1": filtered_v1,
            "method_v2": filtered_v2,
            "method_v3": filtered_v3,
        })
    
    # 計算欄位寬度
    col_widths = {
        "input": max(len("問題 (Input)"), max(len(r["input"]) for r in results)),
        "original": max(len("原始回應 (Output)"), max(len(format_cell(r["original"], 80)) for r in results)),
        "method_v1": max(len("方法1: 只移除標籤"), max(len(format_cell(r["method_v1"], 80)) for r in results)),
        "method_v2": max(len("方法2: 標籤+指示詞"), max(len(format_cell(r["method_v2"], 80)) for r in results)),
        "method_v3": max(len("方法3: 完整過濾"), max(len(format_cell(r["method_v3"], 80)) for r in results)),
    }
    
    # 限制最大寬度
    max_cell_width = 80
    for key in col_widths:
        if col_widths[key] > max_cell_width:
            col_widths[key] = max_cell_width
    
    # 打印表格
    print("\n" + "=" * 200)
    print("過濾方法比較表格")
    print("=" * 200)
    print()
    
    # 表頭
    header = (
        f"{'問題 (Input)':<{col_widths['input']}} | "
        f"{'原始回應 (Output)':<{col_widths['original']}} | "
        f"{'方法1: 只移除標籤':<{col_widths['method_v1']}} | "
        f"{'方法2: 標籤+指示詞':<{col_widths['method_v2']}} | "
        f"{'方法3: 完整過濾':<{col_widths['method_v3']}}"
    )
    print(header)
    print("-" * len(header))
    
    # 數據行
    for i, result in enumerate(results, 1):
        # 格式化每個欄位
        input_cell = format_cell(result["input"], col_widths["input"])
        original_cell = format_cell(result["original"], col_widths["original"])
        v1_cell = format_cell(result["method_v1"], col_widths["method_v1"])
        v2_cell = format_cell(result["method_v2"], col_widths["method_v2"])
        v3_cell = format_cell(result["method_v3"], col_widths["method_v3"])
        
        row = (
            f"{input_cell:<{col_widths['input']}} | "
            f"{original_cell:<{col_widths['original']}} | "
            f"{v1_cell:<{col_widths['method_v1']}} | "
            f"{v2_cell:<{col_widths['method_v2']}} | "
            f"{v3_cell:<{col_widths['method_v3']}}"
        )
        print(row)
        print("-" * len(header))
    
    print()
    
    # 打印詳細結果（完整文字）
    print("\n" + "=" * 200)
    print("詳細結果（完整文字）")
    print("=" * 200)
    print()
    
    for i, result in enumerate(results, 1):
        print(f"\n[測試 {i}]")
        print(f"問題: {safe_encode(result['input'])}")
        print(f"\n原始回應:")
        print(f"  {safe_encode(result['original'])}")
        print(f"\n方法1 (只移除標籤):")
        print(f"  {safe_encode(result['method_v1'])}")
        print(f"\n方法2 (標籤+指示詞):")
        print(f"  {safe_encode(result['method_v2'])}")
        print(f"\n方法3 (完整過濾):")
        print(f"  {safe_encode(result['method_v3'])}")
        print("\n" + "-" * 100)


def save_results_to_file(test_cases: List[Dict[str, str]], output_file: str = "filter_comparison_results.json"):
    """將結果保存到 JSON 檔案"""
    results = []
    
    for test_case in test_cases:
        original_output = test_case["output"]
        
        results.append({
            "input": test_case["input"],
            "original_output": original_output,
            "filtered_v1_only_tags": test_filter_method_v1(original_output),
            "filtered_v2_tags_and_indicators": test_filter_method_v2(original_output),
            "filtered_v3_complete": test_filter_method_v3(original_output),
        })
    
    output_path = Path(__file__).parent.parent / output_file
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n結果已保存到: {output_path}")


def main():
    """主函數"""
    print("=" * 100)
    print("思考過程過濾方法比較測試")
    print("=" * 100)
    print()
    
    # 優先使用模擬數據進行測試（因為包含明確的思考過程模式）
    # 如果需要測試真實 Ollama，可以取消註解下面的代碼
    use_mock_data = True
    
    if use_mock_data:
        print("使用模擬測試數據（包含明顯的思考過程模式）...")
        test_cases = MOCK_TEST_CASES
    else:
        # 嘗試使用真實 Ollama
        print("嘗試連接本地 Ollama...")
        test_questions = [
            "妳是誰",
            "什麼是人工智慧",
            "Python 和 Java 的差異是什麼",
            "如何提升工作效率",
        ]
        
        for question in test_questions:
            print(f"  測試問題: {question}")
            response = call_ollama_direct(question)
            if response:
                test_cases.append({
                    "input": question,
                    "output": response,
                })
                print(f"    [OK] 成功取得回應")
            else:
                print(f"    [WARN] 無法取得回應，將使用模擬數據")
                break
        
        # 如果無法使用真實 Ollama，使用模擬數據
        if not test_cases:
            print("\n使用模擬測試數據...")
            test_cases = MOCK_TEST_CASES
    
    if not test_cases:
        print("[ERROR] 沒有可用的測試數據")
        return
    
    print(f"\n共有 {len(test_cases)} 個測試案例")
    print()
    
    # 打印比較表格
    print_comparison_table(test_cases)
    
    # 保存結果到檔案
    save_results_to_file(test_cases)
    
    print("\n" + "=" * 100)
    print("測試完成")
    print("=" * 100)


if __name__ == "__main__":
    main()

