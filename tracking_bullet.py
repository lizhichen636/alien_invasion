import pygame
from pygame.sprite import Sprite
import math

class TrackingBullet(Sprite):
    """Boss projectile: tracks ship for a limited duration, then flies straight."""

    def __init__(self, ai_game, x, y, speed, tracking_duration):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.ship = ai_game.ship
        self.speed = speed
        self.tracking_duration = tracking_duration
        self.birth_time = pygame.time.get_ticks()

        r = self.settings.tracking_bullet_radius
        color = self.settings.tracking_bullet_color

        self.image = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (r, r), r)
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()

        self.rect.centerx = x
        self.rect.centery = y
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)

        self.vx = 0.0
        self.vy = 1.0

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.birth_time < self.tracking_duration:
            dx = self.ship.rect.centerx - self.x
            dy = self.ship.rect.centery - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.vx = dx / dist
                self.vy = dy / dist

        self.x += self.vx * self.speed
        self.y += self.vy * self.speed
        self.rect.centerx = self.x
        self.rect.centery = self.y

        if (self.rect.bottom < 0 or self.rect.top > self.settings.screen_height
                or self.rect.right < 0 or self.rect.left > self.settings.screen_width):
            self.kill()

    def draw_bullet(self):
        self.screen.blit(self.image, self.rect)