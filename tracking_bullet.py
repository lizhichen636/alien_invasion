import pygame
from pygame.sprite import Sprite
import math

class TrackingBullet(Sprite):
    """追踪子弹，仅在前 tracking_duration 毫秒内追踪，之后直线飞行"""
    def __init__(self, ai_game, x, y, speed, tracking_duration):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.ship = ai_game.ship
        self.speed = speed
        self.tracking_duration = tracking_duration
        self.birth_time = pygame.time.get_ticks()
        
        # 子弹外观（红色圆形）
        self.radius = 5
        self.color = (255, 0, 0)
        
        self.image = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.color, (self.radius, self.radius), self.radius)
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        
        self.rect.centerx = x
        self.rect.centery = y
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)
        
        # 当前速度方向（单位向量），初始向下
        self.vx = 0
        self.vy = 1
        
    def update(self):
        current_time = pygame.time.get_ticks()
        # 如果在追踪时间内，更新方向指向飞船
        if current_time - self.birth_time < self.tracking_duration:
            target_x = self.ship.rect.centerx
            target_y = self.ship.rect.centery
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.hypot(dx, dy)
            if distance != 0:
                self.vx = dx / distance
                self.vy = dy / distance
        # 超出追踪时间后，保持当前方向不变（直线飞行）
        
        # 更新位置
        self.x += self.vx * self.speed
        self.y += self.vy * self.speed
        self.rect.centerx = self.x
        self.rect.centery = self.y
        
        # 超出屏幕则删除
        if (self.rect.bottom < 0 or self.rect.top > self.settings.screen_height or
            self.rect.right < 0 or self.rect.left > self.settings.screen_width):
            self.kill()
    
    def draw_bullet(self):
        self.screen.blit(self.image, self.rect)