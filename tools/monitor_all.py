"""完整的監控儀表板

同時顯示本地 Ollama 和 GCP Agent Engine 的使用情況。
"""
import asyncio
import sys
from pathlib import Path

# 添加項目路徑
sys.path.insert(0, str(Path(__file__).parent))

from monitor_ollama_usage import OllamaMonitor
from monitor_gcp_agent_engine import GCPAgentEngineMonitor

# GCP 配置
PROJECT_ID = "gen-lang-client-0927009312"
REGION = "us-central1"
AGENT_ENGINE_ID = "4304733158277906432"


async def show_complete_dashboard(minutes: int = 60):
    """顯示完整儀表板"""
    print("\n" + "=" * 70)
    print(" " * 15 + "地端模型完整監控儀表板")
    print("=" * 70 + "\n")
    
    # 1. 顯示本地 Ollama 情況
    print("\n" + "🔵 " + "本地 Ollama 服務".center(66) + "\n")
    ollama_monitor = OllamaMonitor()
    await ollama_monitor.show_usage()
    
    print("\n\n")
    
    # 2. 顯示 GCP Agent Engine 情況
    print("\n" + "🟢 " + "GCP Agent Engine".center(66) + "\n")
    gcp_monitor = GCPAgentEngineMonitor(
        project_id=PROJECT_ID,
        region=REGION,
        agent_id=AGENT_ENGINE_ID
    )
    gcp_monitor.show_usage(minutes=minutes)
    
    print("\n" + "=" * 70)
    print(" " * 20 + "監控完成")
    print("=" * 70 + "\n")


def main():
    """主函數"""
    import argparse
    
    parser = argparse.ArgumentParser(description="完整監控儀表板")
    parser.add_argument(
        "--minutes",
        type=int,
        default=60,
        help="查詢 GCP 日誌的時間範圍（分鐘，預設: 60）"
    )
    
    args = parser.parse_args()
    
    asyncio.run(show_complete_dashboard(minutes=args.minutes))


if __name__ == "__main__":
    main()

