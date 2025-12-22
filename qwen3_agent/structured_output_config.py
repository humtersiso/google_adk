"""Ollama Structured Outputs 配置

根據 https://docs.ollama.com/capabilities/structured-outputs
使用 JSON schema 強制模型輸出結構化的回應，避免思考過程混入輸出。
"""

# 方案 1：簡單 JSON 格式（推薦）
# 只包含答案字段，完全避免思考過程
SIMPLE_JSON_FORMAT = {
    "type": "object",
    "properties": {
        "answer": {
            "type": "string",
            "description": "最終回答內容，使用繁體中文，不包含任何思考過程或元數據"
        }
    },
    "required": ["answer"]
}

# 方案 2：包含思考過程的 JSON 格式（可選，用於調試）
# 如果希望保留思考過程用於調試，可以使用這個格式
THINKING_JSON_FORMAT = {
    "type": "object",
    "properties": {
        "thinking": {
            "type": "string",
            "description": "思考過程（可選），僅用於內部推理"
        },
        "answer": {
            "type": "string",
            "description": "最終回答內容，使用繁體中文"
        }
    },
    "required": ["answer"]
}

# 預設使用簡單格式（方案 1）
DEFAULT_FORMAT = SIMPLE_JSON_FORMAT

# 如果使用簡單的 "json" 字符串格式（不需要 schema）
# 可以直接使用：format = "json"

