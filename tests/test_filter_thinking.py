"""測試思考過程過濾功能"""
import sys
from pathlib import Path

# 添加專案根目錄到路徑
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from qwen3_agent.agent import filter_thinking_process


def test_filter_thinking():
    """測試過濾函數"""
    
    test_cases = [
        # 測試案例：(輸入, 預期輸出關鍵字)
        (
            "好的，用戶問我「你是誰」，我需要根據角色設定來回答。首先確認問題類型...我是 Qwen3，一個通用型 AI 助理。",
            "我是 Qwen3"
        ),
        (
            "根據您的問題，我需要先思考一下。讓我來解釋一下。人工智慧是讓機器模擬人類智能的技術。",
            "人工智慧是讓機器模擬人類智能"
        ),
        (
            "我需要先確認這個問題的類型。針對這個問題，我應該這樣回答。Python 是一種程式語言。",
            "Python 是一種程式語言"
        ),
        (
            "讓我思考一下如何回答這個問題。首先我來確認一下。答案是 42。",
            "答案是 42"
        ),
        (
            "我是 Qwen3，一個通用型 AI 助理。",  # 沒有思考過程，應該保持不變
            "我是 Qwen3"
        ),
        (
            "好的，我來為您解釋一下。首先需要定義核心概念。機器學習是人工智慧的一個分支。",
            "機器學習是人工智慧"
        ),
    ]
    
    print("=" * 60)
    print("測試思考過程過濾功能")
    print("=" * 60)
    print()
    
    passed = 0
    failed = 0
    
    for i, (input_text, expected_keyword) in enumerate(test_cases, 1):
        filtered = filter_thinking_process(input_text)
        
        print(f"測試 {i}:")
        print(f"  輸入: {input_text[:50]}...")
        print(f"  輸出: {filtered}")
        print(f"  預期包含: {expected_keyword}")
        
        # 檢查輸出是否包含預期關鍵字且不包含思考過程開頭
        has_keyword = expected_keyword in filtered
        has_thinking = any(word in filtered for word in ["好的，", "我需要", "讓我", "根據您的問題"])
        
        if has_keyword and not has_thinking:
            print(f"  ✅ 通過")
            passed += 1
        else:
            print(f"  ❌ 失敗 (包含關鍵字: {has_keyword}, 無思考過程: {not has_thinking})")
            failed += 1
        print()
    
    print("=" * 60)
    print(f"測試結果: {passed} 通過, {failed} 失敗")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = test_filter_thinking()
    sys.exit(0 if success else 1)

