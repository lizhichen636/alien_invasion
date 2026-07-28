import pygame
from pygame.sprite import Sprite

class Bullet(Sprite):
    """管理飞船所发射子弹的类"""
    
    def __init__(self, ai_game):
        """在飞船的当前位置创建一个子弹对象"""
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color
        
        # 在（0，0）处创建一个表示子弹的矩形，再设置正确的位置
        self.rect = pygame.Rect(0, 0, self.settings.bullet_width,
            self.settings.bullet_height)
        self.rect.midtop = ai_game.ship.rect.midtop
        # 储存用浮点数表示子弹的位置
        self.y = float(self.rect.y)
        
        # 创建子弹的 Surface 用于生成 mask（为了碰撞检测）
        self.image = pygame.Surface((self.settings.bullet_width, self.settings.bullet_height), pygame.SRCALPHA)
        self.image.fill(self.color)
        self.mask = pygame.mask.from_surface(self.image)
        
        # 穿透次数：从设置中读取
        self.pierce_remaining = self.settings.bullet_pierce_count
        
        # 额外子弹标记（不计入总数上限）
        self.is_extra = False
        
        # 如果有穿透能力，改变子弹颜色以示区别
        if self.pierce_remaining > 0:
            self.color = self.settings.bullet_pierce_color
            self.image.fill(self.color)
            self.mask = pygame.mask.from_surface(self.image)
        
    def update(self):
        """向上移动子弹"""
        self.y -= self.settings.bullet_speed
        self.rect.y = self.y
    
    def use_pierce(self):
        """消耗一次穿透次数，返回 True 表示子弹应保留"""
        if self.pierce_remaining > 0:
            self.pierce_remaining -= 1
            return True  # 这次碰撞消耗掉一次穿透，子弹保留
        return False  # 无剩余穿透，子弹应消失
        
    def draw_bullet(self):
        """在屏幕上绘制子弹"""
        pygame.draw.rect(self.screen, self.color, self.rect)