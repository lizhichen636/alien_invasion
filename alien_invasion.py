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
from power_up_selector import PowerUpSelector
from health_pack import HealthPack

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
        self.health_packs = pygame.sprite.Group()
        
        self.boss = None
        self.boss_active = False
        
        self._create_fleet()
        
        self.game_active = False
        self.play_button = Button(self, "Play")
        self.power_up_selector = PowerUpSelector(self)
        
    def run_game(self):
        while True:
            self._check_events()
            
            if self.game_active and not self.power_up_selector.is_active():
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
                self._update_boss()
                self._update_health_packs()
                self._check_level_for_boss()
                
            if not self.power_up_selector.is_active():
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
                if bullet.use_pierce():
                    # 穿透弹：消耗一次穿透，子弹保留
                    pass
                else:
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
        
        # 清空所有子弹
        self.bullets.empty()
        self.alien_bullets.empty()
        self.aliens.empty()
        self.health_packs.empty()
        
        # 触发能力选择界面（选择完成后会恢复游戏并生成外星人）
        self.power_up_selector.trigger_selection()
        
        # 生成5个新的小外星人（在暂停前创建，选择后恢复即可见）
        self._create_fleet(5)
    
    def _update_boss(self):
        if self.boss_active and self.boss is not None:
            self.boss.update()
            self.boss.draw_health_bar(self.screen)
    
    def _update_health_packs(self):
        """更新血包：自动过期 + 检查飞船拾取 + 子弹拾取。"""
        self.health_packs.update()
        for hp in self.health_packs.copy():
            # 飞船碰撞拾取
            if hp.rect.colliderect(self.ship.rect):
                self._collect_health_pack(hp)
                continue
            # 玩家子弹碰撞拾取（子弹不消失，仅收集血包）
            for bullet in self.bullets:
                if hp.rect.colliderect(bullet.rect):
                    self._collect_health_pack(hp)
                    break
    
    def _collect_health_pack(self, hp):
        """拾取血包：生命+1，移除血包。"""
        if self.stats.ships_left < self.settings.health_pack_max_lives:
            self.stats.ships_left += 1
            self.sb.prep_ships()
        self.health_packs.remove(hp)
    
    def _check_level_for_boss(self):
        if not self.game_active:
            return
        if (self.stats.level >= self.settings.boss_level_interval
                and self.stats.level % self.settings.boss_level_interval == 0
                and not self.boss_active):
            self.aliens.empty()
            self.alien_bullets.empty()
            self.bullets.empty()
            self.boss = Boss(self, self.stats.level)
            self.boss_active = True
    
    def _check_bullet_alien_collisions(self, number=0):
        if self.boss_active:
            return
        # 手动检测碰撞以支持穿透
        bullets_to_remove = []
        aliens_to_remove = []
        for bullet in self.bullets:
            for alien in self.aliens:
                if alien in aliens_to_remove:
                    continue
                dx = alien.rect.x - bullet.rect.x
                dy = alien.rect.y - bullet.rect.y
                if bullet.mask.overlap(alien.mask, (dx, dy)):
                    aliens_to_remove.append(alien)
                    if bullet.use_pierce():
                        # 穿透弹：消耗一次穿透，子弹保留
                        pass
                    else:
                        bullets_to_remove.append(bullet)
                    break  # 一颗子弹一帧只碰撞一个外星人
        
        # 移除被击中的外星人和子弹
        killed_count = len(aliens_to_remove)
        for alien in aliens_to_remove:
            # 1% 概率掉落血包（仅在非Boss关）
            if not self.boss_active and random.random() < self.settings.health_pack_drop_chance:
                hp = HealthPack(self, alien.rect.centerx, alien.rect.centery)
                self.health_packs.add(hp)
            self.aliens.remove(alien)
        for bullet in bullets_to_remove:
            self.bullets.remove(bullet)
        
        if killed_count > 0:
            self.stats.score += self.settings.alien_points * killed_count
            self.settings.kill_number += killed_count
            self._create_fleet(killed_count)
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
        """玩家子弹与外星子弹碰撞检测，穿透弹消耗一次穿透但保留"""
        bullets_to_remove = []
        ab_to_remove = []
        for bullet in self.bullets:
            for ab in self.alien_bullets:
                if ab in ab_to_remove:
                    continue
                dx = ab.rect.x - bullet.rect.x
                dy = ab.rect.y - bullet.rect.y
                if bullet.mask.overlap(ab.mask, (dx, dy)):
                    ab_to_remove.append(ab)
                    if bullet.use_pierce():
                        pass  # 穿透弹保留
                    else:
                        bullets_to_remove.append(bullet)
                    break
        for b in bullets_to_remove:
            self.bullets.remove(b)
        for ab in ab_to_remove:
            self.alien_bullets.remove(ab)
    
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
                self._check_power_up_selection(mouse_pos)
    
    def _check_play_button(self, mouse_pos):
        # 如果选择面板活跃，不要处理 Play 按钮点击
        if self.power_up_selector.is_active():
            return
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            self.settings.initialize_dynamic_settings()
            self.stats.rest_stats()
            self.power_up_selector.reset()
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
            self.health_packs.empty()
            
            self._create_fleet()
            self.ship.center_ship()
            pygame.mouse.set_visible(False)
    
    def _check_power_up_selection(self, mouse_pos):
        """处理能力选择界面的鼠标点击。"""
        if self.power_up_selector.is_active():
            self.power_up_selector.handle_selection(mouse_pos)

    def _check_keydown_events(self, event):
        # 能力选择界面活跃时，数字键用于选择
        if self.power_up_selector.is_active():
            if event.key == pygame.K_1:
                self.power_up_selector.handle_key_selection(1)
            elif event.key == pygame.K_2:
                self.power_up_selector.handle_key_selection(2)
            elif event.key == pygame.K_3:
                self.power_up_selector.handle_key_selection(3)
            return
        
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
        # 只统计非额外子弹（主弹），额外子弹不限数量
        main_count = sum(1 for b in self.bullets if not b.is_extra)
        if main_count < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)
            # 额外子弹概率判定（不消耗子弹上限）
            self._fire_extra_bullets()
    
    def _fire_extra_bullets(self):
        """根据额外子弹概率，在飞船附近发射额外子弹（不计算子弹上限）"""
        chance = self.settings.extra_bullet_chance
        if chance <= 0:
            return
        guaranteed = int(chance)
        fractional = chance - guaranteed
        for _ in range(guaranteed):
            self._spawn_extra_bullet()
        if fractional > 0 and random.random() < fractional:
            self._spawn_extra_bullet()
    
    def _spawn_extra_bullet(self):
        """在飞船附近随机偏移位置生成一枚额外子弹"""
        extra = Bullet(self)
        extra.is_extra = True
        offset = random.choice([-1, 1]) * random.randint(
            self.settings.extra_bullet_offset_min,
            self.settings.extra_bullet_offset_max)
        extra.rect.centerx += offset
        extra.y = float(extra.rect.y)
        self.bullets.add(extra)
    
    def _create_fleet(self, alien_number=5):
        if self.boss_active:
            return
        aliens = []
        alien_width, alien_height = self.settings.alien_width, self.settings.alien_height
        x_max = self.settings.screen_width - alien_width
        y_max = 0
        while len(aliens) < alien_number:
            # each alien independently rolls its type per configured weights
            alien_type = random.choices(
                ['normal', 'boss'],
                weights=[self.settings.alien_normal_chance,
                         self.settings.alien_elite_chance])[0]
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
                    for offset in self.settings.elite_bullet_offsets:
                        extra = AlienBullet(self, bullet_x + offset, bullet_y,
                                           bullet_speed)
                        self.alien_bullets.add(extra)
                        self.all_sprites.add(extra)
        
        # Boss射击（追踪子弹）
        if self.boss_active and self.boss is not None:
            if self.boss.if_shoot():
                bx, by = self.boss.get_shoot_position()
                for offset in self.settings.boss_bullet_offsets:
                    track_bullet = TrackingBullet(
                        self, bx + offset, by,
                        self.settings.boss_bullet_speed,
                        self.boss.tracking_duration)
                    self.alien_bullets.add(track_bullet)
                    self.all_sprites.add(track_bullet)
    
    def _ship_hit(self):
        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1
            self.sb.prep_ships()
            
            self.bullets.empty()
            self.alien_bullets.empty()
            self.health_packs.empty()
            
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
        for hp in self.health_packs.sprites():
            hp.draw()
        self.aliens.draw(self.screen)
        if self.boss_active and self.boss:
            self.screen.blit(self.boss.image, self.boss.rect)
            self.boss.draw_health_bar(self.screen)
        
        self.sb.show_score()
        if not self.game_active and not self.power_up_selector.is_active():
            self.play_button.draw_button()
        # 能力选择面板（最顶层绘制）
        self.power_up_selector.display_options()
        pygame.display.flip()

if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()