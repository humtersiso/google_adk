"""GCP Agent Engine 使用情況監控工具

查看部署在 GCP Agent Engine 的 Agent 調用情況和日誌。
"""
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
import subprocess
import json

# GCP 配置
PROJECT_ID = "gen-lang-client-0927009312"
REGION = "us-central1"
AGENT_ENGINE_ID = "4304733158277906432"  # 從部署輸出中獲取


class GCPAgentEngineMonitor:
    """GCP Agent Engine 監控類"""
    
    def __init__(self, project_id: str, region: str, agent_id: str):
        self.project_id = project_id
        self.region = region
        self.agent_id = agent_id
    
    def get_agent_info(self):
        """獲取 Agent 基本信息"""
        print("=" * 70)
        print("GCP Agent Engine 使用情況監控")
        print("=" * 70)
        print(f"專案 ID: {self.project_id}")
        print(f"區域: {self.region}")
        print(f"Agent Engine ID: {self.agent_id}")
        print(f"查詢時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # 使用 gcloud 查詢 Agent 信息
        cmd = [
            "gcloud", "ai", "reasoning-engines", "describe",
            self.agent_id,
            f"--project={self.project_id}",
            f"--region={self.region}",
            "--format=json"
        ]
        
        try:
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                check=True,
                shell=True,  # Windows 上需要 shell=True
                encoding='utf-8',
                errors='ignore'
            )
            agent_info = json.loads(result.stdout)
            
            print("📊 Agent 信息")
            print("-" * 70)
            print(f"  顯示名稱: {agent_info.get('displayName', '未知')}")
            print(f"  描述: {agent_info.get('description', '無')}")
            print(f"  創建時間: {agent_info.get('createTime', '未知')}")
            print(f"  更新時間: {agent_info.get('updateTime', '未知')}")
            print(f"  狀態: {agent_info.get('state', '未知')}")
            print()
        except subprocess.CalledProcessError as e:
            print("❌ 無法獲取 Agent 信息")
            print(f"   錯誤: {e.stderr}")
            print()
        except Exception as e:
            print(f"❌ 查詢失敗: {e}")
            print()
    
    def get_logs(self, minutes: int = 60, limit: int = 50):
        """獲取最近的日誌"""
        print("📋 最近的調用日誌")
        print("-" * 70)
        print(f"查詢過去 {minutes} 分鐘的日誌（最多 {limit} 條）")
        print()
        
        # 計算時間範圍
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=minutes)
        
        # 使用 gcloud logging 查詢
        filter_str = (
            f'resource.type="aiplatform.googleapis.com/ReasoningEngine" '
            f'AND resource.labels.reasoning_engine_id="{self.agent_id}" '
            f'AND timestamp>="{start_time.isoformat()}Z"'
        )
        
        cmd = [
            "gcloud", "logging", "read",
            filter_str,
            f"--project={self.project_id}",
            f"--limit={limit}",
            "--format=json"
        ]
        
        try:
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                check=True,
                shell=True,  # Windows 上需要 shell=True
                encoding='utf-8',
                errors='ignore'
            )
            logs = json.loads(result.stdout) if result.stdout.strip() else []
            
            if logs:
                print(f"找到 {len(logs)} 條日誌記錄:")
                print()
                
                for i, log in enumerate(logs, 1):
                    timestamp = log.get("timestamp", "")
                    severity = log.get("severity", "INFO")
                    text_payload = log.get("textPayload", "")
                    json_payload = log.get("jsonPayload", {})
                    
                    # 格式化時間
                    if timestamp:
                        try:
                            from dateutil.parser import parse as parse_date
                            dt = parse_date(timestamp)
                            time_str = dt.strftime('%Y-%m-%d %H:%M:%S')
                        except:
                            time_str = timestamp
                    else:
                        time_str = "未知時間"
                    
                    print(f"日誌 #{i}:")
                    print(f"  時間: {time_str}")
                    print(f"  級別: {severity}")
                    
                    if text_payload:
                        # 顯示前 200 字符
                        preview = text_payload[:200]
                        if len(text_payload) > 200:
                            preview += "..."
                        print(f"  內容: {preview}")
                    elif json_payload:
                        print(f"  內容: {json.dumps(json_payload, ensure_ascii=False, indent=2)[:300]}...")
                    
                    print()
            else:
                print("  沒有找到日誌記錄")
                print("  這可能表示：")
                print("    - Agent 還沒有被調用")
                print("    - 日誌還沒有生成")
                print("    - 需要檢查日誌過濾條件")
            print()
            
        except subprocess.CalledProcessError as e:
            print("❌ 無法查詢日誌")
            print(f"   錯誤: {e.stderr}")
            print("   提示: 請確認已登入 gcloud 並有適當權限")
            print()
        except Exception as e:
            print(f"❌ 查詢失敗: {e}")
            print()
    
    def show_usage(self, minutes: int = 60):
        """顯示使用情況"""
        self.get_agent_info()
        self.get_logs(minutes=minutes)


def main():
    """主函數"""
    import argparse
    
    parser = argparse.ArgumentParser(description="監控 GCP Agent Engine 使用情況")
    parser.add_argument(
        "--minutes",
        type=int,
        default=60,
        help="查詢過去多少分鐘的日誌（預設: 60）"
    )
    parser.add_argument(
        "--agent-id",
        type=str,
        default=AGENT_ENGINE_ID,
        help=f"Agent Engine ID（預設: {AGENT_ENGINE_ID}）"
    )
    
    args = parser.parse_args()
    
    monitor = GCPAgentEngineMonitor(
        project_id=PROJECT_ID,
        region=REGION,
        agent_id=args.agent_id
    )
    
    monitor.show_usage(minutes=args.minutes)
    
    print("=" * 70)
    print("💡 提示:")
    print("  1. 在 GCP Console 查看完整日誌:")
    print(f"     https://console.cloud.google.com/logs/query?project={PROJECT_ID}")
    print("  2. 查看 Agent Engine 詳情:")
    print(f"     https://console.cloud.google.com/vertex-ai/agent-builder/agent-engine?project={PROJECT_ID}")
    print("=" * 70)


if __name__ == "__main__":
    main()

