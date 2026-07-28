import pygame.font
from pygame.sprite import Group
from pathlib import Path
from ship import Ship
import json
import os, sys
from game_stats import get_local_path   # 新增导入

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class Scoreboard:
    def __init__(self, ai_game):
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.settings = ai_game.settings
        self.stats = ai_game.stats

        self.text_color = self.settings.scoreboard_text_color
        default_font = pygame.font.get_default_font()
        self.font = pygame.font.Font(default_font, self.settings.scoreboard_font_size)

        self.prep_score()
        self.prep_high_score()
        self.prep_level()
        self.prep_ships()

    def prep_score(self):
        rounded_score = round(self.stats.score, -1)
        score_str = f"{rounded_score:,}"
        self.score_image = self.font.render(score_str, True,
            self.text_color, self.settings.bg_color)
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.screen_rect.right - self.settings.scoreboard_margin_right
        self.score_rect.top = self.settings.scoreboard_margin_top

    def prep_high_score(self):
        # 重新从本地读取最高分（确保最新）
        local_json = get_local_path("src/data/height_score.json")
        if os.path.exists(local_json):
            path = Path(local_json)
            self.stats.high_score = json.loads(path.read_text())
        # 否则保持不变
        high_score = round(self.stats.high_score, -1)
        high_score_str = f"{high_score:,}"
        self.high_score_image = self.font.render(high_score_str, True,
            self.text_color, self.settings.bg_color)
        self.high_score_rect = self.high_score_image.get_rect()
        self.high_score_rect.centerx = self.screen_rect.centerx
        self.high_score_rect.top = self.score_rect.top

    def prep_level(self):
        level_str = str(f'Level:{self.stats.level}')
        self.level_image = self.font.render(level_str, True,
                self.text_color, self.settings.bg_color)
        self.level_rect = self.level_image.get_rect()
        self.level_rect.right = self.score_rect.right
        self.level_rect.top = self.score_rect.bottom + self.settings.scoreboard_level_gap

    def prep_ships(self):
        self.ships = Group()
        for ship_number in range(self.stats.ships_left):
            ship = Ship(self.ai_game)
            ship.rect.x = self.settings.scoreboard_ship_margin_left + ship_number * ship.rect.width
            ship.rect.y = self.settings.scoreboard_ship_margin_top
            self.ships.add(ship)

    def show_score(self):
        self.screen.blit(self.score_image, self.score_rect)
        self.screen.blit(self.high_score_image, self.high_score_rect)
        self.screen.blit(self.level_image, self.level_rect)
        self.ships.draw(self.screen)

    def check_high_score(self):
        if self.stats.score > self.stats.high_score:
            self.stats.high_score = self.stats.score
            # 写入到 exe 旁边的本地文件
            local_path = get_local_path("src/data/height_score.json")
            path = Path(local_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(self.stats.high_score))
            self.prep_high_score()