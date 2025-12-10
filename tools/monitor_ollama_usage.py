"""Ollama 使用情況監控工具

查看本地 Ollama 服務的調用情況和統計信息。
"""
import json
import sys
from datetime import datetime
from typing import Dict, List, Optional
import httpx
import asyncio
from pathlib import Path

# 從 config 讀取配置
sys.path.insert(0, str(Path(__file__).parent))
from qwen3_agent.config import LOCAL_OLLAMA_URL


class OllamaMonitor:
    """Ollama 監控類"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or LOCAL_OLLAMA_URL.replace(":11434", ":11434")
        if not self.base_url.startswith("http"):
            self.base_url = f"http://{self.base_url}"
    
    async def get_models(self) -> List[Dict]:
        """獲取可用模型列表"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    data = response.json()
                    return data.get("models", [])
                return []
        except Exception as e:
            print(f"獲取模型列表失敗: {e}")
            return []
    
    async def get_ps(self) -> List[Dict]:
        """獲取正在運行的進程（調用）"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/ps")
                if response.status_code == 200:
                    return response.json()
                return {"processes": []}
        except Exception as e:
            print(f"獲取運行進程失敗: {e}")
            return {"processes": []}
    
    async def get_version(self) -> Dict:
        """獲取 Ollama 版本信息"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/version")
                if response.status_code == 200:
                    return response.json()
                return {}
        except Exception as e:
            print(f"獲取版本信息失敗: {e}")
            return {}
    
    async def show_usage(self):
        """顯示使用情況"""
        print("=" * 70)
        print("Ollama 服務使用情況監控")
        print("=" * 70)
        print(f"服務地址: {self.base_url}")
        print(f"查詢時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # 獲取版本信息
        print("📊 服務信息")
        print("-" * 70)
        version_info = await self.get_version()
        if version_info:
            print(f"  版本: {version_info.get('version', '未知')}")
        else:
            print("  無法獲取版本信息")
        print()
        
        # 獲取模型列表
        print("📦 可用模型")
        print("-" * 70)
        models = await self.get_models()
        if models:
            for model in models:
                name = model.get("name", "未知")
                size = model.get("size", 0)
                size_gb = size / (1024**3)
                modified = model.get("modified_at", "")
                print(f"  • {name}")
                print(f"    大小: {size_gb:.2f} GB")
                print(f"    修改時間: {modified}")
                print()
        else:
            print("  無可用模型或無法連接")
        print()
        
        # 獲取運行進程
        print("🔄 當前運行中的調用")
        print("-" * 70)
        ps_data = await self.get_ps()
        processes = ps_data.get("processes", []) if isinstance(ps_data, dict) else []
        
        if processes:
            for i, proc in enumerate(processes, 1):
                model = proc.get("model", "未知")
                created = proc.get("created_at", "")
                # 計算運行時間
                if created:
                    try:
                        from dateutil.parser import parse as parse_date
                        created_dt = parse_date(created)
                        duration = datetime.now(created_dt.tzinfo) - created_dt
                        duration_str = f"{duration.seconds} 秒"
                        if duration.seconds > 60:
                            duration_str = f"{duration.seconds // 60} 分 {duration.seconds % 60} 秒"
                    except:
                        duration_str = "未知"
                else:
                    duration_str = "未知"
                
                print(f"  調用 #{i}:")
                print(f"    模型: {model}")
                print(f"    開始時間: {created}")
                print(f"    運行時間: {duration_str}")
                print()
        else:
            print("  目前沒有運行中的調用")
        print()
        
        print("=" * 70)
        print("提示: Ollama 日誌通常在服務器控制台輸出")
        print("      可以查看 Ollama 服務的標準輸出以獲取詳細調用記錄")
        print("=" * 70)


async def main():
    """主函數"""
    monitor = OllamaMonitor()
    await monitor.show_usage()


if __name__ == "__main__":
    asyncio.run(main())

