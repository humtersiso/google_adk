"""JSON Schema 模型定義（使用 Pydantic）

根據 Ollama 文檔：https://docs.ollama.com/capabilities/structured-outputs
使用 Pydantic 模型定義 JSON schema，然後使用 model_json_schema() 傳遞給 Ollama。
"""
from pydantic import BaseModel


class AnswerResponse(BaseModel):
    """答案回應模型
    
    用於 Structured Outputs，確保模型只返回答案內容。
    """
    answer: str


# 預設使用 AnswerResponse 的 schema
DEFAULT_ANSWER_SCHEMA = AnswerResponse.model_json_schema()

