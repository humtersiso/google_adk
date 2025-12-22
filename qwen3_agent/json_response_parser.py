"""JSON 回應解析器

用於解析 Ollama structured outputs 的 JSON 格式回應。
如果使用 structured outputs，模型會返回 JSON 格式，我們需要解析並提取答案。
"""
import json
import sys
from typing import Optional


def parse_json_response(text: str) -> Optional[str]:
    """解析 JSON 格式的回應，提取 answer 字段
    
    這個函數能夠處理以下情況：
    1. 純 JSON 格式：`{"answer": "..."}`
    2. Markdown 代碼塊：```json\n{"answer": "..."}\n```
    3. 混合內容（思考過程 + JSON）：`思考過程... { "answer": "..." }`
    
    Args:
        text: 模型返回的文字內容（可能是純 JSON 或包含思考過程+JSON）
    
    Returns:
        解析後的答案文字，如果解析失敗則返回 None
    """
    if not text or not text.strip():
        return None
    
    try:
        # 方法 1：嘗試直接解析整個文字（如果是純 JSON）
        text_stripped = text.strip()
        
        # 移除 markdown 代碼塊標記
        if text_stripped.startswith("```json"):
            text_stripped = text_stripped[7:].strip()
        elif text_stripped.startswith("```"):
            text_stripped = text_stripped[3:].strip()
        
        if text_stripped.endswith("```"):
            text_stripped = text_stripped[:-3].strip()
        
        # 嘗試直接解析
        try:
            data = json.loads(text_stripped)
            if isinstance(data, dict) and "answer" in data:
                answer = data["answer"]
                if isinstance(answer, str):
                    return answer.strip()
        except json.JSONDecodeError:
            pass  # 繼續嘗試其他方法
        
        # 方法 2：從文字中提取 JSON 部分（處理混合內容）
        # 尋找第一個 { 和匹配的 } 之間的內容
        first_brace = text.find('{')
        if first_brace >= 0:
            # 從第一個 { 開始，找到匹配的 }
            brace_count = 0
            json_end = -1
            for i in range(first_brace, len(text)):
                if text[i] == '{':
                    brace_count += 1
                elif text[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = i + 1
                        break
            
            if json_end > first_brace:
                json_text = text[first_brace:json_end].strip()
                try:
                    data = json.loads(json_text)
                    if isinstance(data, dict):
                        if "answer" in data:
                            answer = data["answer"]
                            if isinstance(answer, str):
                                return answer.strip()
                        # 如果沒有 answer 字段，但只有一個字符串字段，使用它
                        if len(data) == 1:
                            key = list(data.keys())[0]
                            value = data[key]
                            if isinstance(value, str):
                                return value.strip()
                except json.JSONDecodeError:
                    pass  # 繼續嘗試其他方法
        
        # 如果都失敗，返回 None（不打印警告，因為這可能是正常的非 JSON 回應）
        return None
        
    except Exception as e:
        # 其他錯誤，靜默返回 None
        return None


def extract_answer_from_json(text: str) -> Optional[str]:
    """從 JSON 回應中提取答案（別名，方便使用）"""
    return parse_json_response(text)
