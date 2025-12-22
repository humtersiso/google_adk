"""測試 Ollama Structured Outputs 功能

測試 Qwen3 模型是否支援 JSON 格式輸出，以及 JSON 解析是否正常。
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


def test_ollama_structured_output():
    """測試 Ollama 的 structured outputs 功能"""
    print("=" * 80)
    print("測試 Ollama Structured Outputs")
    print("=" * 80)
    print()
    
    ollama_url = LOCAL_OLLAMA_URL.rstrip('/')
    model_name = OLLAMA_MODEL_NAME
    
    print(f"Ollama URL: {ollama_url}")
    print(f"模型名稱: {model_name}")
    print()
    
    # 測試 1：簡單 JSON 格式（format: "json"）
    print("-" * 80)
    print("測試 1：簡單 JSON 格式（format: 'json'）")
    print("-" * 80)
    
    test_prompt = "請用繁體中文回答：妳是誰？"
    
    payload = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": test_prompt}
        ],
        "stream": False,
        "format": "json"  # 簡單 JSON 格式
    }
    
    try:
        response = requests.post(
            f"{ollama_url}/api/chat",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        content = result.get("message", {}).get("content", "")
        
        print(f"原始回應：")
        print(content)
        print()
        
        # 嘗試解析 JSON
        parsed = parse_json_response(content)
        if parsed:
            print("JSON 解析成功：")
            print(parsed)
        else:
            print("JSON 解析失敗（回應可能不是有效的 JSON）")
        
        print()
        
    except requests.exceptions.RequestException as e:
        print(f"請求失敗：{e}")
        print()
    
    # 測試 2：JSON Schema 格式
    print("-" * 80)
    print("測試 2：JSON Schema 格式（使用 SIMPLE_JSON_FORMAT）")
    print("-" * 80)
    
    payload2 = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": test_prompt}
        ],
        "stream": False,
        "format": SIMPLE_JSON_FORMAT  # JSON Schema
    }
    
    try:
        response = requests.post(
            f"{ollama_url}/api/chat",
            json=payload2,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        content = result.get("message", {}).get("content", "")
        
        print(f"原始回應：")
        print(content)
        print()
        
        # 嘗試解析 JSON
        parsed = parse_json_response(content)
        if parsed:
            print("JSON 解析成功：")
            print(parsed)
        else:
            print("JSON 解析失敗（回應可能不是有效的 JSON）")
        
        print()
        
    except requests.exceptions.RequestException as e:
        print(f"請求失敗：{e}")
        print()
    
    # 測試 3：包含 schema 在 prompt 中（最佳實踐）
    print("-" * 80)
    print("測試 3：在 prompt 中包含 schema 說明（最佳實踐）")
    print("-" * 80)
    
    schema_description = json.dumps(SIMPLE_JSON_FORMAT, ensure_ascii=False, indent=2)
    enhanced_prompt = f"""{test_prompt}

請以 JSON 格式回答，格式如下：
{schema_description}

請確保回應是有效的 JSON 格式，只包含 answer 字段。"""
    
    payload3 = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": enhanced_prompt}
        ],
        "stream": False,
        "format": SIMPLE_JSON_FORMAT
    }
    
    try:
        response = requests.post(
            f"{ollama_url}/api/chat",
            json=payload3,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        content = result.get("message", {}).get("content", "")
        
        print(f"原始回應：")
        print(content)
        print()
        
        # 嘗試解析 JSON
        parsed = parse_json_response(content)
        if parsed:
            print("JSON 解析成功：")
            print(parsed)
        else:
            print("JSON 解析失敗（回應可能不是有效的 JSON）")
        
        print()
        
    except requests.exceptions.RequestException as e:
        print(f"請求失敗：{e}")
        print()
    
    # 測試 4：對比普通回應（沒有 format）
    print("-" * 80)
    print("測試 4：普通回應（沒有 format 參數，對比用）")
    print("-" * 80)
    
    payload4 = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": test_prompt}
        ],
        "stream": False
        # 沒有 format 參數
    }
    
    try:
        response = requests.post(
            f"{ollama_url}/api/chat",
            json=payload4,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        content = result.get("message", {}).get("content", "")
        
        print(f"普通回應（可能包含思考過程）：")
        print(content[:500] + "..." if len(content) > 500 else content)
        print()
        
        # 檢查是否包含思考標籤
        if "<think>" in content or "<think>" in content:
            print("包含思考過程標籤")
        else:
            print("沒有明顯的思考過程標籤")
        
        print()
        
    except requests.exceptions.RequestException as e:
        print(f"請求失敗：{e}")
        print()
    
    print("=" * 80)
    print("測試完成")
    print("=" * 80)


if __name__ == "__main__":
    test_ollama_structured_output()

