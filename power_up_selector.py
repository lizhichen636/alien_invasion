"""
PowerUpSelector — Boss power-up selection interface.
"""

import pygame
import math
from typing import Optional, List

from power_up import PowerUpType, PowerUpAbility, AbilitySelectionState


class PowerUpSelector:
    """Power-up selection panel after boss defeat. Beautiful tech-style UI."""

    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        self.screen_rect = game.screen.get_rect()
        self.settings = game.settings
        self.stats = game.stats

        self.selection_state = AbilitySelectionState()

        # ── Colors ──
        self.overlay_alpha = 200
        self.panel_bg = (18, 20, 35, 245)
        self.panel_border = (90, 130, 210)
        self.title_color = (255, 210, 50)
        self.subtitle_color = (160, 175, 210)
        self.card_bg = (30, 32, 52)
        self.card_hover_bg = (42, 45, 72)
        self.card_border = (58, 65, 95)
        self.card_hover_border = (110, 155, 255)
        self.text_color = (235, 240, 250)
        self.desc_color = (155, 162, 185)
        self.hint_color = (120, 130, 160)
        self.accent_color = (100, 200, 255)
        self.stat_color = (255, 210, 80)
        self.glow_color = (80, 140, 255, 30)

        # ── Fonts ──
        default_font = pygame.font.get_default_font()
        self.title_font = pygame.font.Font(default_font, 40)
        self.sub_font = pygame.font.Font(default_font, 19)
        self.card_name_font = pygame.font.Font(default_font, 25)
        self.card_desc_font = pygame.font.Font(default_font, 16)
        self.card_stat_font = pygame.font.Font(default_font, 15)
        self.hint_font = pygame.font.Font(default_font, 17)

        self.abilities: List[PowerUpAbility] = []
        self.option_rects: List[pygame.Rect] = []
        self._anim_timer = 0
        self._setup_abilities()

    def _setup_abilities(self):
        self.abilities = [
            PowerUpAbility(
                ability_id=PowerUpType.BULLET_COUNT,
                name="Extended Mag",
                description="Max bullets on screen +1",
            ),
            PowerUpAbility(
                ability_id=PowerUpType.BULLET_PIERCE,
                name="Piercing Round",
                description="Bullet pierces 1 enemy before vanishing",
            ),
            PowerUpAbility(
                ability_id=PowerUpType.EXTRA_BULLET,
                name="Multi Shot",
                description="Chance to fire extra bullets (stackable)",
            ),
        ]

    # ═══════════════════════════════════════════
    #  触发 & 选择
    # ═══════════════════════════════════════════

    def trigger_selection(self):
        for ab in self.abilities:
            ab.stack_count = self.stats.power_ups.get(ab.ability_id.value, 0)
        self.selection_state.set_options(self.abilities)
        self.selection_state.is_active = True
        pw, ph = 600, 470
        self.selection_state.display_dimensions = (pw, ph)
        sw, sh = self.settings.screen_width, self.settings.screen_height
        self.selection_state.display_position = ((sw - pw) // 2, (sh - ph) // 2)
        self.game.game_active = False
        self._create_option_rects()

    def _create_option_rects(self):
        self.option_rects.clear()
        pw, ph = self.selection_state.display_dimensions
        px, py = self.selection_state.display_position
        card_w = pw - 60
        card_h = 90
        gap = 14
        start_y = py + 100
        for i in range(3):
            self.option_rects.append(pygame.Rect(
                px + 30, start_y + i * (card_h + gap), card_w, card_h))

    def handle_selection(self, mouse_pos) -> Optional[PowerUpAbility]:
        if not self.selection_state.is_active:
            return None
        for i, r in enumerate(self.option_rects):
            if r.collidepoint(mouse_pos):
                return self._confirm_selection(i)
        return None

    def handle_key_selection(self, key_num: int) -> Optional[PowerUpAbility]:
        if not self.selection_state.is_active:
            return None
        idx = key_num - 1
        if 0 <= idx < 3:
            return self._confirm_selection(idx)
        return None

    def _confirm_selection(self, index: int) -> Optional[PowerUpAbility]:
        self.selection_state.select(index)
        ability = self.selection_state.get_selected_ability()
        if ability:
            self._apply_ability(ability)
        # 选择完成后重置所有敌人的射击计时器，避免暂停期间累积
        self._reset_enemy_timers()
        self.selection_state.is_active = False
        self.selection_state.selection_complete = True
        self.game.game_active = True
        return ability

    def _reset_enemy_timers(self):
        """重置所有敌人（外星人 + Boss）的射击计时器，防止暂停期间累积。"""
        now = pygame.time.get_ticks()
        for alien in self.game.aliens.sprites():
            alien.last_shot_time = now
        if self.game.boss_active and self.game.boss:
            self.game.boss.last_shot_time = now

    # ═══════════════════════════════════════════
    #  能力生效
    # ═══════════════════════════════════════════

    def _apply_ability(self, ability: PowerUpAbility):
        aid = ability.ability_id
        if aid == PowerUpType.BULLET_COUNT:
            self.settings.bullets_allowed += 1
            self.stats.power_ups["bullet_count"] += 1
        elif aid == PowerUpType.BULLET_PIERCE:
            self.settings.bullet_pierce_enabled = True
            self.settings.bullet_pierce_count += 1
            self.stats.power_ups["bullet_pierce"] += 1
        elif aid == PowerUpType.EXTRA_BULLET:
            if self.stats.power_ups["extra_bullet"] == 0:
                self.settings.extra_bullet_chance = self.settings.extra_bullet_base_chance
            else:
                self.settings.extra_bullet_chance += self.settings.extra_bullet_increment
            self.stats.power_ups["extra_bullet"] += 1

    def reset(self):
        self.selection_state.reset()
        for ab in self.abilities:
            ab.deactivate()
            ab.is_selected = False
            ab.stack_count = 0

    # ═══════════════════════════════════════════
    #  绘制（核心美化）
    # ═══════════════════════════════════════════

    def display_options(self):
        if not self.selection_state.is_active:
            return
        self._anim_timer += 1
        mouse_pos = pygame.mouse.get_pos()
        pw, ph = self.selection_state.display_dimensions
        px, py = self.selection_state.display_position

        # ── 1. 全屏暗色遮罩 ──
        overlay = pygame.Surface(
            (self.screen_rect.width, self.screen_rect.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, self.overlay_alpha))
        self.screen.blit(overlay, (0, 0))

        # ── 2. 面板阴影 ──
        shadow = pygame.Surface((pw + 10, ph + 10), pygame.SRCALPHA)
        shadow.fill((0, 0, 0, 120))
        self.screen.blit(shadow, (px - 5, py - 5))

        # ── 3. 面板主体 ──
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        panel.fill(self.panel_bg)
        # 边框（外发光效果）
        pygame.draw.rect(panel, self.panel_border, panel.get_rect(), 2,
                         border_radius=14)
        self.screen.blit(panel, (px, py))

        # ── 4. 顶部装饰光条 ──
        glow_rect = pygame.Rect(px + 40, py + 2, pw - 80, 3)
        pygame.draw.rect(self.screen, (100, 170, 255, 80), glow_rect,
                         border_radius=2)

        # ── 5. 标题 ──
        title = self.title_font.render(":: Power Upgrade ::", True, self.title_color)
        tr = title.get_rect(center=(px + pw // 2, py + 38))
        self.screen.blit(title, tr)

        # ── 6. 副标题 ──
        sub = self.sub_font.render(
            f"Level {self.stats.level} Boss Defeated - Choose One Upgrade",
            True, self.subtitle_color)
        sr = sub.get_rect(center=(px + pw // 2, py + 68))
        self.screen.blit(sub, sr)

        # ── 7. 分隔线 ──
        sep_y = py + 86
        pygame.draw.line(self.screen, (45, 50, 75),
                         (px + 35, sep_y), (px + pw - 35, sep_y), 1)

        # ── 8. 三张能力卡片 ──
        key_labels = ["[1]", "[2]", "[3]"]
        stat_labels = [
            lambda: f"Current cap: {self.settings.bullets_allowed}",
            lambda: f"Pierces: {self.settings.bullet_pierce_count}",
            lambda: f"Chance: {int(self.settings.extra_bullet_chance * 100)}%",
        ]
        card_descriptions = [
            "+1 to max bullets allowed on screen",
            "Bullet pierces 1 enemy per stack (golden)",
            "Extra bullets ignore cap; chance stacks past 100%",
        ]

        for i, (ability, rect) in enumerate(
                zip(self.abilities, self.option_rects)):
            hover = rect.collidepoint(mouse_pos)
            pulse = abs(math.sin(self._anim_timer * 0.04 + i)) * 0.15

            # 卡片底色
            bg = self._lerp_color(self.card_bg, self.card_hover_bg,
                                  0.85 if hover else 0)
            if ability.stack_count > 0:
                bg = self._lerp_color(bg, (50, 45, 35), 0.12)

            pygame.draw.rect(self.screen, bg, rect, border_radius=10)

            # 卡片边框 — 悬停时发光
            bcol = self._lerp_color(self.card_border,
                                    self.card_hover_border,
                                    0.9 if hover else 0)
            bw = 3 if hover else 1
            pygame.draw.rect(self.screen, bcol, rect, bw, border_radius=10)

            # 悬停光晕
            if hover:
                glow = pygame.Surface(
                    (rect.width + 8, rect.height + 8), pygame.SRCALPHA)
                a = int(50 + pulse * 40)
                glow.fill((110, 160, 255, a))
                self.screen.blit(glow, (rect.x - 4, rect.y - 4))

            # ── 图标（圆形背景 + pygame 手绘图标） ──
            cx, cy = rect.x + 35, rect.centery
            circ_color = self._lerp_color(
                (50, 55, 80), (80, 120, 200), 0.5 if hover else 0.2)
            pygame.draw.circle(self.screen, circ_color, (cx, cy), 24)
            pygame.draw.circle(self.screen, bcol, (cx, cy), 24, 2)
            self._draw_icon(i, cx, cy, hover)

            # ── 名称 ──
            name_s = self.card_name_font.render(ability.name, True,
                                                self.text_color)
            self.screen.blit(name_s, (rect.x + 70, rect.y + 8))

            # ── 描述 ──
            desc_s = self.card_desc_font.render(card_descriptions[i], True,
                                                self.desc_color)
            self.screen.blit(desc_s, (rect.x + 70, rect.y + 36))

            # ── 当前状态数值 ──
            try:
                stat_text = stat_labels[i]()
            except Exception:
                stat_text = ""
            if stat_text:
                stat_s = self.card_stat_font.render(stat_text, True,
                                                    self.stat_color)
                self.screen.blit(stat_s, (rect.x + 70, rect.y + 56))

            # ── 快捷键 ──
            key_s = self.hint_font.render(key_labels[i], True,
                                          self.hint_color)
            kr = key_s.get_rect(midright=(rect.right - 14, rect.y + 18))
            self.screen.blit(key_s, kr)

            # ── 叠加次数 ──
            if ability.stack_count > 0:
                stk = f"Stack x{ability.stack_count}"
                stk_s = self.card_stat_font.render(stk, True,
                                                   (200, 180, 100))
                skr = stk_s.get_rect(
                    midright=(rect.right - 14, rect.bottom - 14))
                self.screen.blit(stk_s, skr)

        # ── 9. 底部提示 ──
        tip = self.hint_font.render(
            "Click a card  or  press 1 / 2 / 3 to select",
            True, self.hint_color)
        tpr = tip.get_rect(center=(px + pw // 2, py + ph - 22))
        self.screen.blit(tip, tpr)

    # ═══════════════════════════════════════════
    #  工具方法
    # ═══════════════════════════════════════════

    @staticmethod
    def _lerp_color(a, b, t):
        """线性插值颜色 a→b，t∈[0,1]"""
        return tuple(int(ac + (bc - ac) * t) for ac, bc in zip(a, b))

    def _draw_icon(self, idx: int, cx: int, cy: int, hover: bool):
        """用 pygame 原生绘制三个能力的图标（避免 emoji 方格问题）。"""
        icon_color = (220, 230, 255) if hover else (180, 195, 230)
        accent = (100, 180, 255) if hover else (80, 140, 210)

        if idx == 0:
            # ── 扩容弹匣：三枚子弹并排 ──
            for j in range(3):
                bx = cx - 12 + j * 12
                pygame.draw.rect(self.screen, icon_color,
                                 (bx - 3, cy - 10, 6, 18), border_radius=2)
                pygame.draw.rect(self.screen, accent,
                                 (bx - 2, cy - 10, 4, 6), border_radius=1)

        elif idx == 1:
            # ── 穿透弹头：子弹穿过菱形靶标 ──
            # 菱形靶标
            pts = [(cx + 8, cy - 10), (cx + 18, cy), (cx + 8, cy + 10),
                   (cx - 2, cy)]
            pygame.draw.polygon(self.screen, accent, pts, 2)
            # 子弹（水平长条）
            pygame.draw.rect(self.screen, (255, 200, 50),
                             (cx - 18, cy - 2, 24, 5), border_radius=2)
            # 弹头
            pts2 = [(cx + 6, cy - 4), (cx + 6, cy + 4), (cx + 11, cy)]
            pygame.draw.polygon(self.screen, (255, 220, 80), pts2)

        elif idx == 2:
            # ── 多重射击：大子弹 + 旁边小子弹 ──
            # 大子弹
            pygame.draw.rect(self.screen, icon_color,
                             (cx - 9, cy - 8, 10, 16), border_radius=3)
            pygame.draw.rect(self.screen, accent,
                             (cx - 8, cy - 8, 6, 6), border_radius=2)
            # 小子弹（右上方）
            pygame.draw.rect(self.screen, (200, 160, 100),
                             (cx + 3, cy - 11, 6, 10), border_radius=2)
            pygame.draw.rect(self.screen, (220, 180, 120),
                             (cx + 4, cy - 11, 3, 4), border_radius=1)

    def is_active(self):
        return self.selection_state.is_active