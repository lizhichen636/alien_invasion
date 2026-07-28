import pygame
from pygame.sprite import Sprite


class HealthPack(Sprite):
    """Dropped by aliens (1 % chance). Ship or player bullet can collect it for +1 life.
    Automatically expires after a configurable lifespan."""

    def __init__(self, ai_game, x, y):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings

        size = self.settings.health_pack_size
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self._draw_cross(size)

        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y

        self.spawn_time = pygame.time.get_ticks()
        self.lifespan = self.settings.health_pack_lifespan

    def _draw_cross(self, size):
        """Render a bold red cross."""
        cross_color = self.settings.health_pack_cross_color
        highlight = self.settings.health_pack_highlight_color
        bar_w = size // 4
        bar_l = size
        cx = size // 2
        cy = size // 2

        v_rect = pygame.Rect(cx - bar_w // 2, 0, bar_w, bar_l)
        h_rect = pygame.Rect(0, cy - bar_w // 2, bar_l, bar_w)
        pygame.draw.rect(self.image, cross_color, v_rect)
        pygame.draw.rect(self.image, cross_color, h_rect)
        pygame.draw.rect(self.image, highlight, v_rect, 2)
        pygame.draw.rect(self.image, highlight, h_rect, 2)

    def update(self):
        """Kill self when lifespan expires."""
        if pygame.time.get_ticks() - self.spawn_time >= self.lifespan:
            self.kill()

    def draw(self):
        """Draw with a brief blink animation when fresh."""
        elapsed = pygame.time.get_ticks() - self.spawn_time
        blink_dur = self.settings.health_pack_blink_duration
        blink_int = self.settings.health_pack_blink_interval
        scale = self.settings.health_pack_blink_scale

        if elapsed < blink_dur and (elapsed // blink_int) % 2 == 0:
            w = int(self.rect.width * scale)
            h = int(self.rect.height * scale)
            img = pygame.transform.scale(self.image, (w, h))
            r = img.get_rect(center=self.rect.center)
            self.screen.blit(img, r)
        else:
            self.screen.blit(self.image, self.rect)
