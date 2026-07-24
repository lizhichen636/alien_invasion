import pygame
from pygame.sprite import Sprite
from random import randint

class AlienBullet(Sprite):
    """管理外星人子弹发射的类"""
    
    def __init__(self, ai_game, x, y, speed=2):
        super().__init__()
        
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.alien_bullet_color
        
        self.rect = pygame.Rect(0, 0, self.settings.alien_bullet_width,
            self.settings.alien_bullet_height)
        
        temp_surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        temp_surface.fill(self.color)
        self.mask = pygame.mask.from_surface(temp_surface)
        
        # 初始位置
        self.rect.midbottom = (x, y)
        self.y = float(self.rect.y)
        
        # 子弹属性
        self.speed = speed
        
    def update(self):
        self.y += self.speed
        self.rect.y = self.y
            
    def draw_alien_bullet(self):
        """在屏幕上绘制子弹"""
        pygame.draw.rect(self.screen, self.color, self.rect)
    
    def draw_bullet(self):
        """统一绘制接口（与飞船子弹、追踪子弹保持一致）"""
        self.draw_alien_bullet()