import pygame
from pygame.sprite import Sprite
import random
import os, sys


def resource_path(relative_path):
    """Resolve path for PyInstaller bundles and dev environments."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class Alien(Sprite):
    """Normal alien (green) or elite mini-boss (red / larger)."""

    def __init__(self, ai_game, x, y, alien_type="normal"):
        super().__init__()
        self.settings = ai_game.settings
        self.stats = ai_game.stats

        # ── sprite image ──
        if alien_type == 'normal':
            img_path = self.settings.alien_normal_image
        else:
            img_path = self.settings.alien_elite_image
        self.image = pygame.image.load(resource_path(img_path)).convert_alpha()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.y = float(self.rect.y)
        self.x = float(self.rect.x)

        self.alien_type = alien_type

        # ── movement ──
        self.speed = self.settings.alien_speed
        self.direction = random.choice([-1, 1])

        # ── shooting timer ──
        self.last_shot_time = pygame.time.get_ticks()
        speed_ratio = self.settings.alien_speed_initial / self.speed

        if alien_type == 'normal':
            base = random.randint(self.settings.alien_normal_shot_min,
                                  self.settings.alien_normal_shot_max)
        else:
            base = random.randint(self.settings.alien_elite_shot_min,
                                  self.settings.alien_elite_shot_max)
        self.shot_interval = base * speed_ratio

    def update(self):
        """Move alien downward + sideways; wrap at screen edges; kill if off bottom."""
        self.y += self.settings.alien_speed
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
        """Return True if it is time to fire a bullet, and reset cooldown."""
        now = pygame.time.get_ticks()
        if now - self.last_shot_time < self.shot_interval:
            return False
        self.last_shot_time = now
        speed_ratio = self.settings.alien_speed_initial / self.settings.alien_speed
        if self.alien_type == 'normal':
            base = random.randint(self.settings.alien_normal_shot_min,
                                  self.settings.alien_normal_shot_max)
        else:
            base = random.randint(self.settings.alien_elite_shot_min,
                                  self.settings.alien_elite_shot_max)
        self.shot_interval = base * speed_ratio
        return True

    def get_shoot_position(self):
        """Return (x, y) for the bullet spawn point (bottom-centre)."""
        return self.rect.centerx, self.rect.bottom


class Boss(Sprite):
    """Boss enemy that appears every N levels."""

    def __init__(self, ai_game, level):
        super().__init__()
        self.settings = ai_game.settings
        self.stats = ai_game.stats
        self.screen = ai_game.screen
        self.ship = ai_game.ship

        # ── attributes from settings ──
        self.health, self.speed, self.points, self.tracking_duration = \
            self.settings.get_boss_attributes(level)
        self.max_health = self.health

        # ── sprite (scaled elite image) ──
        self.image = pygame.image.load(
            resource_path(self.settings.alien_elite_image)).convert_alpha()
        scale = self.settings.boss_image_scale
        self.image = pygame.transform.scale(
            self.image,
            (int(self.image.get_width() * scale),
             int(self.image.get_height() * scale)))
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()

        self.rect.centerx = self.settings.screen_width // 2
        self.rect.y = self.settings.boss_top_boundary
        self.y = float(self.rect.y)
        self.x = float(self.rect.x)

        # ── movement ──
        self.direction = 1
        self.vertical_speed = self.speed * self.settings.boss_vertical_speed_ratio

        # ── shooting timer ──
        self.last_shot_time = pygame.time.get_ticks()
        cycle = level // self.settings.boss_level_interval
        factor = self.settings.boss_shoot_interval_cycle_factor
        self.shoot_interval = self.settings.boss_shoot_interval / (
            1 + (cycle - 1) * factor)
        if self.shoot_interval < self.settings.boss_min_shoot_interval:
            self.shoot_interval = self.settings.boss_min_shoot_interval

    def update(self):
        """Horizontal + vertical bounce within screen bounds."""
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
        top = self.settings.boss_top_boundary
        bottom = self.settings.screen_height // 2
        if self.rect.top <= top:
            self.rect.top = top
            self.y = self.rect.y
            self.vertical_speed = abs(self.vertical_speed)
        elif self.rect.bottom >= bottom:
            self.rect.bottom = bottom
            self.y = self.rect.y
            self.vertical_speed = -abs(self.vertical_speed)

    def draw_health_bar(self, screen):
        """Render boss health bar above its sprite."""
        bw = self.settings.boss_health_bar_width
        bh = self.settings.boss_health_bar_height
        offset = self.settings.boss_health_bar_offset_y
        fill_width = int((self.health / self.max_health) * bw)

        outline_rect = pygame.Rect(
            self.rect.centerx - bw // 2, self.rect.top - offset, bw, bh)
        fill_rect = pygame.Rect(
            self.rect.centerx - bw // 2, self.rect.top - offset,
            fill_width, bh)

        pygame.draw.rect(screen, self.settings.boss_health_bar_fill_color,
                         fill_rect)
        pygame.draw.rect(screen, self.settings.boss_health_bar_outline_color,
                         outline_rect, 2)

    def if_shoot(self):
        """Return True when cooldown has elapsed."""
        now = pygame.time.get_ticks()
        if now - self.last_shot_time >= self.shoot_interval:
            self.last_shot_time = now
            return True
        return False

    def get_shoot_position(self):
        """Return (x, y) spawn point for boss projectiles."""
        return self.rect.centerx, self.rect.bottom

    def hit(self):
        """Reduce health by 1. Return True if boss is dead."""
        self.health -= 1
        return self.health <= 0