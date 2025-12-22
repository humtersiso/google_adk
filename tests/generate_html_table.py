"""生成 HTML 格式的比較表格"""
import json
import sys
from pathlib import Path

# 添加專案根目錄到 Python 路徑
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 讀取測試結果
results_file = project_root / "filter_comparison_results.json"

if not results_file.exists():
    print(f"錯誤：找不到結果檔案 {results_file}")
    print("請先執行 tests/test_filter_comparison.py")
    sys.exit(1)

with open(results_file, 'r', encoding='utf-8') as f:
    results = json.load(f)

# 生成 HTML
html = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>思考過程過濾方法比較</title>
    <style>
        body {
            font-family: "Microsoft JhengHei", Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1400px;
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
            font-size: 14px;
        }
        th {
            background-color: #4CAF50;
            color: white;
            padding: 12px;
            text-align: left;
            position: sticky;
            top: 0;
        }
        td {
            padding: 10px;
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
            width: 15%;
        }
        .output-col {
            width: 25%;
        }
        .method-col {
            width: 20%;
        }
        .original {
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
        .empty {
            color: #999;
            font-style: italic;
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
        <h1>思考過程過濾方法比較表格</h1>
        
        <div class="summary">
            <h2>測試說明</h2>
            <ul>
                <li><strong>方法1：只移除標籤</strong> - 僅移除 &lt;think&gt;、&lt;thought&gt; 等標籤</li>
                <li><strong>方法2：標籤+指示詞</strong> - 移除標籤 + 移除開頭指示詞（如「好的，」「我需要」等）</li>
                <li><strong>方法3：完整過濾</strong> - 使用 filter_thinking_process 完整過濾（當前實現）</li>
            </ul>
        </div>

        <table>
            <thead>
                <tr>
                    <th class="input-col">問題 (Input)</th>
                    <th class="output-col original">原始回應 (Output)</th>
                    <th class="method-col method-1">方法1: 只移除標籤</th>
                    <th class="method-col method-2">方法2: 標籤+指示詞</th>
                    <th class="method-col method-3">方法3: 完整過濾</th>
                </tr>
            </thead>
            <tbody>
"""

for i, result in enumerate(results, 1):
    input_text = result.get("input", "")
    original = result.get("original_output", "")
    filtered_v1 = result.get("filtered_v1_only_tags", "")
    filtered_v2 = result.get("filtered_v2_tags_and_indicators", "")
    filtered_v3 = result.get("filtered_v3_complete", "")
    
    def format_html_text(text):
        if not text or text.strip() == "":
            return '<span class="empty">(空)</span>'
        # 轉義 HTML 特殊字符
        text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        text = text.replace("\n", "<br>")
        return f'<div class="text-content">{text}</div>'
    
    html += f"""
                <tr>
                    <td class="input-col">{format_html_text(input_text)}</td>
                    <td class="original">{format_html_text(original)}</td>
                    <td class="method-1">{format_html_text(filtered_v1)}</td>
                    <td class="method-2">{format_html_text(filtered_v2)}</td>
                    <td class="method-3">{format_html_text(filtered_v3)}</td>
                </tr>
    """

html += """
            </tbody>
        </table>
        
        <div class="summary">
            <h2>觀察結果</h2>
            <ul>
                <li>方法1（只移除標籤）在沒有標籤的情況下，無法過濾思考過程</li>
                <li>方法2（標籤+指示詞）可以移除開頭的思考過程指示詞</li>
                <li>方法3（完整過濾）結合了標籤移除、指示詞移除和正則表達式模式匹配</li>
            </ul>
            <p><strong>建議：</strong>使用方法3（完整過濾）作為預設方法，因為它提供了最全面的過濾效果。</p>
        </div>
    </div>
</body>
</html>
"""

# 保存 HTML 文件
output_file = project_root / "filter_comparison_results.html"
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"HTML 表格已生成：{output_file}")
print(f"請在瀏覽器中打開此檔案查看結果")

