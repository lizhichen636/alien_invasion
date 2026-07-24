import sys
from time import sleep
import random

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien_bullet import AlienBullet
from alien import Alien, Boss
from tracking_bullet import TrackingBullet

class AlienInvasion:
    def __init__(self):
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        
        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("Alien Invasion")

        self.stats = GameStats(self)
        self.sb = Scoreboard(self)
        
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.all_sprites = pygame.sprite.Group()
        self.alien_bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        
        self.boss = None
        self.boss_active = False
        
        self._create_fleet()
        
        self.game_active = False
        self.play_button = Button(self, "Play")
        
    def run_game(self):
        while True:
            self._check_events()
            
            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
                self._update_boss()
                self._check_level_for_boss()
                
            self.handle_alien_shooting()
            self._update_screen()
            self.clock.tick(60)
    
    def _update_bullets(self):
        self.bullets.update()
        self.alien_bullets.update()
            
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        for alien_bullet in self.alien_bullets.copy():
            if alien_bullet.rect.bottom >= self.settings.screen_height:
                self.alien_bullets.remove(alien_bullet)
                
        self._check_bullet_alien_collisions()
        self._check_bullet_ship_collisions()
        self._check_bullet_collision()
        self._check_boss_collisions()
        
    def _check_boss_collisions(self):
        if not self.boss_active or self.boss is None:
            return
        for bullet in self.bullets.copy():
            dx = bullet.rect.x - self.boss.rect.x
            dy = bullet.rect.y - self.boss.rect.y
            if self.boss.mask.overlap(bullet.mask, (dx, dy)):
                self.bullets.remove(bullet)
                if self.boss.hit():
                    self._boss_defeated()
                break
    
    def _boss_defeated(self):
        # 加分
        self.stats.score += self.boss.points
        self.sb.prep_score()
        self.sb.check_high_score()
        
        # 移除Boss
        self.boss.kill()
        self.boss = None
        self.boss_active = False
        
        # 重要：击败Boss后等级+1，避免同一等级重复生成Boss
        self.stats.level += 1
        self.sb.prep_level()
        
        # 清空所有子弹，生成5个新的小外星人
        self.bullets.empty()
        self.alien_bullets.empty()
        self.aliens.empty()
        self._create_fleet(5)
    
    def _update_boss(self):
        if self.boss_active and self.boss is not None:
            self.boss.update()
            self.boss.draw_health_bar(self.screen)
    
    def _check_level_for_boss(self):
        if not self.game_active:
            return
        if self.stats.level >= 5 and self.stats.level % 5 == 0 and not self.boss_active:
            self.aliens.empty()
            self.alien_bullets.empty()
            self.bullets.empty()
            self.boss = Boss(self, self.stats.level)
            self.boss_active = True
    
    def _check_bullet_alien_collisions(self, number=0):
        if self.boss_active:
            return
        collisions = pygame.sprite.groupcollide(
            self.bullets, self.aliens, True, True)
        
        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
                self.settings.kill_number += 1
                self._create_fleet(len(aliens))
                
            self.sb.prep_score()
            self.sb.check_high_score()
        
        if self.settings.kill_number >= self.settings.kill_alien_level:
            self.settings.kill_number = 0
            self.settings.increase_speed()
            self.stats.level += 1
            self.sb.prep_level()
    
    def _check_bullet_ship_collisions(self):
        for alien_bullet in self.alien_bullets:
            dx = alien_bullet.rect.x - self.ship.rect.x
            dy = alien_bullet.rect.y - self.ship.rect.y
            if self.ship.mask.overlap(alien_bullet.mask, (dx, dy)):
                self._ship_hit()
    
    def _check_bullet_collision(self):
        pygame.sprite.groupcollide(self.bullets, self.alien_bullets, True, True)
    
    def _check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)
    
    def _check_play_button(self, mouse_pos):
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            self.settings.initialize_dynamic_settings()
            self.stats.rest_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.game_active = True
            
            if self.boss:
                self.boss.kill()
                self.boss = None
            self.boss_active = False
            
            self.bullets.empty()
            self.aliens.empty()
            self.alien_bullets.empty()
            
            self._create_fleet()
            self.ship.center_ship()
            pygame.mouse.set_visible(False)
    
    def _check_keydown_events(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_UP:
            self.ship.moving_up = True
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
    
    def _check_keyup_events(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False  
        elif event.key == pygame.K_UP:
            self.ship.moving_up = False
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = False
    
    def _fire_bullet(self):
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)
    
    def _create_fleet(self, alien_number=5):
        if self.boss_active:
            return
        alien_type = random.choice(['normal', 'normal', 'normal', 'boss'])
        aliens = []
        alien_width, alien_height = 53, 53
        x_max = self.settings.screen_width - alien_width
        y_max = 0
        while len(aliens) < alien_number:
            x_position = random.randint(alien_width, x_max)
            y_position = random.randint(-alien_height, y_max)
            new_alien_rect = pygame.Rect(x_position, y_position, alien_width, alien_height)
            overlap = False
            for alien in aliens:
                if new_alien_rect.colliderect(alien.rect):
                    overlap = True
                    break
            if not overlap:
                new_alien = Alien(self, x_position, y_position, alien_type)
                aliens.append(new_alien)
                self.all_sprites.add(new_alien)
                self.aliens.add(new_alien)
    
    def handle_alien_shooting(self):
        # 普通外星人射击
        for alien in self.aliens:
            if alien.if_shoot():
                bullet_x, bullet_y = alien.get_shoot_position()
                bullet_speed = self.settings.alien_bullet_speed_1
                if alien.alien_type == 'boss':
                    bullet_speed = self.settings.alien_bullet_speed_2
                alien_bullet = AlienBullet(self, bullet_x, bullet_y, bullet_speed)
                self.all_sprites.add(alien_bullet)
                self.alien_bullets.add(alien_bullet)
                if alien.alien_type == 'boss':
                    bullet2 = AlienBullet(self, bullet_x - 15, bullet_y, bullet_speed)
                    bullet3 = AlienBullet(self, bullet_x + 15, bullet_y, bullet_speed)
                    self.alien_bullets.add(bullet2, bullet3)
                    self.all_sprites.add(bullet2, bullet3)
        
        # Boss射击（追踪子弹）
        if self.boss_active and self.boss is not None:
            if self.boss.if_shoot():
                bx, by = self.boss.get_shoot_position()
                for offset in [-15, 0, 15]:
                    track_bullet = TrackingBullet(self, bx + offset, by, self.settings.boss_bullet_speed, self.boss.tracking_duration)
                    self.alien_bullets.add(track_bullet)
                    self.all_sprites.add(track_bullet)
    
    def _ship_hit(self):
        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1
            self.sb.prep_ships()
            
            self.bullets.empty()
            self.alien_bullets.empty()
            
            if self.boss_active:
                self.ship.center_ship()
            else:
                self.aliens.empty()
                self._create_fleet()
                self.ship.center_ship()
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)
    
    def _update_aliens(self):
        if self.boss_active:
            return
        self.aliens.update()
        
        for alien in self.aliens:
            dx = alien.rect.x - self.ship.rect.x
            dy = alien.rect.y - self.ship.rect.y
            if self.ship.mask.overlap(alien.mask, (dx, dy)):
                self._ship_hit()
        
        self._check_aliens_bottom()
    
    def _check_aliens_bottom(self):
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                self._ship_hit()
                break
    
    def _update_screen(self):
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        for alien_bullet in self.alien_bullets.sprites():
            alien_bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)
        if self.boss_active and self.boss:
            self.screen.blit(self.boss.image, self.boss.rect)
            self.boss.draw_health_bar(self.screen)
        
        self.sb.show_score()
        if not self.game_active:
            self.play_button.draw_button()
        pygame.display.flip()

if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()