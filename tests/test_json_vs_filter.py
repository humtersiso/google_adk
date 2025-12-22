"""比較 JSON Structured Outputs 與不同過濾方式的效果

類似 test_filter_comparison.py，但同時測試：
1. JSON 格式輸出（structured outputs）
2. 普通輸出 + 方法一過濾（只移除標籤）
3. 普通輸出 + 方法二過濾（標籤+指示詞）
4. 普通輸出 + 方法三過濾（完整過濾）

生成比較表格（JSON 和 HTML 格式）
"""
import json
import sys
from pathlib import Path

# 添加專案根目錄到 Python 路徑
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    import requests
except ImportError:
    print("錯誤：需要安裝 requests 庫")
    print("執行：pip install requests")
    sys.exit(1)

from qwen3_agent.config import LOCAL_OLLAMA_URL, OLLAMA_MODEL_NAME
from qwen3_agent.structured_output_config import SIMPLE_JSON_FORMAT
from qwen3_agent.json_response_parser import parse_json_response
from qwen3_agent.agent import filter_thinking_process
from tests.test_filter_comparison import (
    test_filter_method_v1,
    test_filter_method_v2,
    THINKING_INDICATORS,
)

# 測試案例（與 test_filter_comparison.py 相同）
TEST_CASES = [
    {"input": "妳是誰"},
    {"input": "什麼是人工智慧"},
    {"input": "Python 和 Java 的差異"},
    {"input": "如何提升工作效率"},
    {"input": "解釋機器學習"},
    {"input": "簡單問答測試"},
]


def get_model_response(prompt: str, use_json_format: bool = False) -> str:
    """獲取模型回應
    
    Args:
        prompt: 用戶輸入
        use_json_format: 是否使用 JSON 格式（structured outputs）
    
    Returns:
        模型的回應文字
    """
    ollama_url = LOCAL_OLLAMA_URL.rstrip('/')
    model_name = OLLAMA_MODEL_NAME
    
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    
    if use_json_format:
        # 使用 JSON Schema（根據測試結果，這是最有效的方式）
        # 同時在 prompt 中包含 schema 說明（最佳實踐）
        schema_description = json.dumps(SIMPLE_JSON_FORMAT, ensure_ascii=False, indent=2)
        enhanced_prompt = f"""{prompt}

請以 JSON 格式回答，格式如下：
{schema_description}

請確保回應是有效的 JSON 格式，只包含 answer 字段，不包含思考過程。"""
        
        payload["messages"][0]["content"] = enhanced_prompt
        payload["format"] = SIMPLE_JSON_FORMAT
    
    try:
        response = requests.post(
            f"{ollama_url}/api/chat",
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        
        result = response.json()
        content = result.get("message", {}).get("content", "")
        return content
        
    except Exception as e:
        print(f"警告：獲取模型回應失敗: {e}", file=sys.stderr)
        return ""


def extract_answer_from_json(json_text: str) -> str:
    """從 JSON 回應中提取答案"""
    answer = parse_json_response(json_text)
    return answer if answer else json_text  # 如果解析失敗，返回原始文字


def run_comparison():
    """運行比較測試"""
    print("=" * 80)
    print("比較 JSON Structured Outputs 與不同過濾方式")
    print("=" * 80)
    print()
    
    results = []
    
    for i, test_case in enumerate(TEST_CASES, 1):
        user_input = test_case["input"]
        print(f"測試案例 {i}/{len(TEST_CASES)}: {user_input}")
        print("-" * 80)
        
        # 獲取 JSON 格式回應
        print("獲取 JSON 格式回應...")
        json_output = get_model_response(user_input, use_json_format=True)
        json_answer = extract_answer_from_json(json_output)
        
        # 獲取普通格式回應
        print("獲取普通格式回應...")
        normal_output = get_model_response(user_input, use_json_format=False)
        
        # 應用不同過濾方式
        filtered_v1 = test_filter_method_v1(normal_output)  # 方法一：只移除標籤
        filtered_v2 = test_filter_method_v2(normal_output)  # 方法二：標籤+指示詞
        filtered_v3 = filter_thinking_process(normal_output)  # 方法三：完整過濾
        
        result = {
            "input": user_input,
            "json_output": json_output,  # 原始 JSON 輸出
            "json_answer": json_answer,  # 從 JSON 提取的答案
            "normal_output": normal_output,  # 普通輸出（原始）
            "filtered_v1_only_tags": filtered_v1,  # 方法一過濾
            "filtered_v2_tags_and_indicators": filtered_v2,  # 方法二過濾
            "filtered_v3_complete": filtered_v3,  # 方法三過濾
        }
        
        results.append(result)
        
        print(f"JSON 答案: {json_answer[:100]}..." if len(json_answer) > 100 else f"JSON 答案: {json_answer}")
        print()
    
    # 保存結果
    output_file = "json_vs_filter_comparison_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"結果已保存到: {output_file}")
    print()
    
    # 生成 HTML 表格
    generate_html_table(results)
    
    return results


def generate_html_table(results):
    """生成 HTML 比較表格"""
    html_content = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JSON Structured Outputs vs 過濾方式比較</title>
    <style>
        body {
            font-family: "Microsoft JhengHei", Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1600px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            font-size: 13px;
        }
        th {
            background-color: #4CAF50;
            color: white;
            padding: 10px;
            text-align: left;
            position: sticky;
            top: 0;
        }
        td {
            padding: 8px;
            border: 1px solid #ddd;
            vertical-align: top;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        tr:hover {
            background-color: #f1f1f1;
        }
        .input-col {
            font-weight: bold;
            color: #2196F3;
            width: 12%;
        }
        .output-col {
            width: 18%;
        }
        .json-output {
            background-color: #e3f2fd;
        }
        .json-answer {
            background-color: #c8e6c9;
            font-weight: bold;
        }
        .normal-output {
            background-color: #fff3cd;
        }
        .method-1 {
            background-color: #e3f2fd;
        }
        .method-2 {
            background-color: #f3e5f5;
        }
        .method-3 {
            background-color: #e8f5e9;
        }
        .text-content {
            white-space: pre-wrap;
            word-wrap: break-word;
            max-height: 200px;
            overflow-y: auto;
        }
        .summary {
            margin: 20px 0;
            padding: 15px;
            background-color: #e8f5e9;
            border-left: 4px solid #4CAF50;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>JSON Structured Outputs vs 過濾方式比較表格</h1>
        
        <div class="summary">
            <h2>測試說明</h2>
            <ul>
                <li><strong>JSON 原始輸出</strong> - 使用 Structured Outputs 的原始 JSON 回應</li>
                <li><strong>JSON 答案</strong> - 從 JSON 中提取的 answer 字段（最終答案）</li>
                <li><strong>普通輸出（原始）</strong> - 不使用 Structured Outputs 的原始回應</li>
                <li><strong>方法1：只移除標籤</strong> - 僅移除 &lt;think&gt; 等標籤</li>
                <li><strong>方法2：標籤+指示詞</strong> - 移除標籤 + 移除開頭指示詞</li>
                <li><strong>方法3：完整過濾</strong> - 使用 filter_thinking_process 完整過濾</li>
            </ul>
        </div>

        <table>
            <thead>
                <tr>
                    <th class="input-col">問題 (Input)</th>
                    <th class="output-col json-output">JSON 原始輸出</th>
                    <th class="output-col json-answer">JSON 答案</th>
                    <th class="output-col normal-output">普通輸出（原始）</th>
                    <th class="output-col method-1">方法1: 只移除標籤</th>
                    <th class="output-col method-2">方法2: 標籤+指示詞</th>
                    <th class="output-col method-3">方法3: 完整過濾</th>
                </tr>
            </thead>
            <tbody>
"""
    
    for result in results:
        # 轉義 HTML 特殊字符
        def escape_html(text):
            if not text:
                return "(空)"
            return (str(text)
                   .replace("&", "&amp;")
                   .replace("<", "&lt;")
                   .replace(">", "&gt;")
                   .replace('"', "&quot;")
                   .replace("'", "&#x27;"))
        
        html_content += f"""
                <tr>
                    <td class="input-col"><div class="text-content">{escape_html(result['input'])}</div></td>
                    <td class="json-output"><div class="text-content">{escape_html(result['json_output'])}</div></td>
                    <td class="json-answer"><div class="text-content">{escape_html(result['json_answer'])}</div></td>
                    <td class="normal-output"><div class="text-content">{escape_html(result['normal_output'])}</div></td>
                    <td class="method-1"><div class="text-content">{escape_html(result['filtered_v1_only_tags'])}</div></td>
                    <td class="method-2"><div class="text-content">{escape_html(result['filtered_v2_tags_and_indicators'])}</div></td>
                    <td class="method-3"><div class="text-content">{escape_html(result['filtered_v3_complete'])}</div></td>
                </tr>
"""
    
    html_content += """
            </tbody>
        </table>
        
        <div class="summary">
            <h2>觀察結果</h2>
            <ul>
                <li><strong>JSON Structured Outputs</strong>：直接輸出結構化答案，不需要過濾，最乾淨</li>
                <li><strong>方法1（只移除標籤）</strong>：如果輸出包含標籤，可以有效過濾</li>
                <li><strong>方法2（標籤+指示詞）</strong>：可以移除標籤和開頭的思考過程指示詞</li>
                <li><strong>方法3（完整過濾）</strong>：最全面的過濾，結合了標籤移除、指示詞移除和正則匹配</li>
            </ul>
            <p><strong>建議：</strong>使用 JSON Structured Outputs 是最佳選擇，因為它根本解決了思考過程問題，不需要後處理過濾。</p>
        </div>
    </div>
</body>
</html>
"""
    
    output_file = "json_vs_filter_comparison_results.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"HTML 表格已生成: {output_file}")
    print()


if __name__ == "__main__":
    results = run_comparison()
    print("=" * 80)
    print("測試完成")
    print("=" * 80)

