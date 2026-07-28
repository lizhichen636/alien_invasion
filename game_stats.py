import json
from pathlib import Path
import os, sys

def resource_path(relative_path):
    """获取程序内部资源（打包后只读）的绝对路径"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def get_local_path(relative_path):
    """获取可执行文件所在目录的本地路径（用于读写）"""
    if getattr(sys, 'frozen', False):
        # 打包后，exe 所在目录
        base_path = os.path.dirname(sys.executable)
    else:
        # 开发环境，当前目录
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class GameStats:
    """跟踪游戏的统计信息"""
    
    def __init__(self, ai_game):
        self.settings = ai_game.settings
        self.rest_stats()   # 调用初始化方法
        
        # 读取最高分：优先从 exe 旁边的本地文件读取，如果没有则从打包内部复制默认值
        local_json = get_local_path("src/data/height_score.json")
        if os.path.exists(local_json):
            path = Path(local_json)
        else:
            # 如果本地没有，使用打包内部的默认模板（只读）
            path = Path(resource_path("src/data/height_score.json"))
        self.high_score = json.loads(path.read_text())
        
    def rest_stats(self):
        """初始化在游戏运行期间可能变化的统计信息"""
        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.level = 1
        # 追踪每种能力被选中的次数
        self.power_ups = {
            "bullet_count": 0,
            "bullet_pierce": 0,
            "extra_bullet": 0,
        }