import pygame
from pygame.sprite import Sprite
import random
import os, sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class Alien(Sprite):
    """普通外星人和精英小怪"""
    def __init__(self, ai_game, x, y, alien_type="normal"):
        super().__init__()
        self.settings = ai_game.settings
        self.stats = ai_game.stats
        
        if alien_type == 'normal':
            self.image = pygame.image.load(resource_path('src/images/new_alien2.bmp')).convert_alpha()
        elif alien_type == 'boss':
            self.image = pygame.image.load(resource_path('src/images/new_alien.bmp')).convert_alpha()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        
        self.rect.x = x
        self.rect.y = y
        self.y = float(self.rect.y)
        self.x = float(self.rect.x)
        
        self.alien_type = alien_type
        # 垂直速度使用当前设置值（每个外星人独立存储创建时的速度）
        self.speed = self.settings.alien_speed
        # 水平移动方向随机
        self.direction = random.choice([-1, 1])
        
        self.last_shot_time = pygame.time.get_ticks()
        
        # 计算射击间隔：基础间隔范围(5000,8000)毫秒，乘以速度比例（速度越快，间隔越小）
        # 速度比例 = 初始速度 / 当前速度（因为速度越快，存在时间越短，需要射得更快）
        speed_ratio = self.settings.alien_speed_initial / self.speed
        base_interval = random.randint(5000, 8000)
        self.shot_interval = base_interval * speed_ratio
        if alien_type == 'boss':
            base_interval = random.randint(3000, 6000)
            self.shot_interval = base_interval * speed_ratio
        
    def update(self):
        self.y += self.settings.alien_speed  # 注意：垂直速度使用全局设置，会随等级变化
        self.rect.y = self.y
        
        self.x += self.settings.alien_speed * self.direction
        self.rect.x = self.x
        
        if self.rect.right >= self.settings.screen_width:
            self.direction = -1
            self.rect.right = self.settings.screen_width - 1
            self.x = self.rect.x
        elif self.rect.left <= 0:
            self.direction = 1
            self.rect.left = 1
            self.x = self.rect.x
        
        if self.rect.top > self.settings.screen_height:
            self.kill()
        
    def if_shoot(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time >= self.shot_interval:
            self.last_shot_time = current_time
            # 重新计算下一次射击间隔（基于当前速度比例）
            speed_ratio = self.settings.alien_speed_initial / self.settings.alien_speed
            base_interval = random.randint(5000, 8000)
            self.shot_interval = base_interval * speed_ratio
            if self.alien_type == 'boss':
                base_interval = random.randint(3000, 6000)
                self.shot_interval = base_interval * speed_ratio
            return True
        return False
        
    def get_shoot_position(self):
        return self.rect.centerx, self.rect.bottom


class Boss(Sprite):
    def __init__(self, ai_game, level):
        super().__init__()
        self.settings = ai_game.settings
        self.stats = ai_game.stats
        self.screen = ai_game.screen
        self.ship = ai_game.ship
        
        self.health, self.speed, self.points, self.tracking_duration = self.settings.get_boss_attributes(level)
        self.max_health = self.health
        
        self.image = pygame.image.load(resource_path('src/images/new_alien.bmp')).convert_alpha()
        self.image = pygame.transform.scale(self.image, (int(self.image.get_width() * 1.5), int(self.image.get_height() * 1.5)))
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        
        self.rect.centerx = self.settings.screen_width // 2
        self.rect.y = 50
        self.y = float(self.rect.y)
        self.x = float(self.rect.x)
        
        self.direction = 1
        self.vertical_speed = self.speed * 0.5
        
        self.last_shot_time = pygame.time.get_ticks()
        # Boss 射击间隔也随等级线性缩短（但不影响总发射期望，玩家主动击败）
        cycle = level // 5
        self.shoot_interval = self.settings.boss_shoot_interval / (1 + (cycle - 1) * 0.1)
        if self.shoot_interval < 200:
            self.shoot_interval = 200
        
    def update(self):
        self.x += self.speed * self.direction
        self.rect.x = self.x
        if self.rect.right >= self.settings.screen_width:
            self.direction = -1
            self.rect.right = self.settings.screen_width - 1
            self.x = self.rect.x
        elif self.rect.left <= 0:
            self.direction = 1
            self.rect.left = 1
            self.x = self.rect.x
        
        self.y += self.vertical_speed
        self.rect.y = self.y
        if self.rect.top <= 50:
            self.rect.top = 50
            self.y = self.rect.y
            self.vertical_speed = abs(self.vertical_speed)
        elif self.rect.bottom >= self.settings.screen_height // 2:
            self.rect.bottom = self.settings.screen_height // 2
            self.y = self.rect.y
            self.vertical_speed = -abs(self.vertical_speed)
    
    def draw_health_bar(self, screen):
        bar_width = 200
        bar_height = 15
        fill = (self.health / self.max_health) * bar_width
        outline_rect = pygame.Rect(self.rect.centerx - bar_width//2, self.rect.top - 20, bar_width, bar_height)
        fill_rect = pygame.Rect(self.rect.centerx - bar_width//2, self.rect.top - 20, fill, bar_height)
        pygame.draw.rect(screen, (255, 0, 0), fill_rect)
        pygame.draw.rect(screen, (255, 255, 255), outline_rect, 2)
    
    def if_shoot(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time >= self.shoot_interval:
            self.last_shot_time = current_time
            return True
        return False
    
    def get_shoot_position(self):
        return self.rect.centerx, self.rect.bottom
    
    def hit(self):
        self.health -= 1
        return self.health <= 0