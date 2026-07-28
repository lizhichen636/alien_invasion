class Settings:
    """《外星人入侵》游戏集中设置中心。
    所有可调节的游戏参数都在此处，直接修改数值即可调整游戏平衡。
    """

    def __init__(self):
        # =========================================================================
        #  显示设置
        # =========================================================================
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (230, 230, 230)

        # =========================================================================
        #  飞船设置
        # =========================================================================
        self.ship_limit = 3                         # 初始生命数
        self.ship_speed_increment = 0.24            # 每升一级增加的速度

        # 飞船图片路径（相对于项目根目录 / PyInstaller 打包目录）
        self.ship_image_path = 'src/images/new_ship.bmp'

        # =========================================================================
        #  玩家子弹设置
        # =========================================================================
        self.bullet_width = 6
        self.bullet_height = 20
        self.bullet_color = (200, 10, 10)           # 默认红色
        self.bullet_speed_increment = 0.24

        # 穿透子弹颜色（金色，能力 #2）
        self.bullet_pierce_color = (255, 200, 0)

        # 额外子弹（能力 #3）的横向偏移范围
        self.extra_bullet_offset_min = 10
        self.extra_bullet_offset_max = 25

        # =========================================================================
        #  外星人子弹设置
        # =========================================================================
        self.alien_bullet_width = 3
        self.alien_bullet_height = 15
        self.alien_bullet_color = (60, 60, 60)

        self.alien_bullet_speed_1_increment = 0.2   # 普通外星人
        self.alien_bullet_speed_2_increment = 0.16  # 精英外星人

        # 精英外星人一次发射 3 枚子弹，横向偏移量
        self.elite_bullet_offsets = [-15, 0, 15]

        # =========================================================================
        #  外星人设置（普通 + 精英小怪）
        # =========================================================================
        self.alien_width = 53
        self.alien_height = 53

        # 每次补充舰队时增加的外星人数
        self.alien_fleet_size_increment = 1

        self.alien_speed_increment = 0.024           # 垂直和水平速度增量

        # 杀死小怪触发升级所需的数量
        self.kill_alien_level = 15

        # 初始每杀一个外星人的得分（每级乘以 score_scale）
        self.score_scale = 1.5

        # 外星人种类生成权重（必须加起来等于 1.0）
        self.alien_normal_chance = 0.75
        self.alien_elite_chance = 0.25

        # 外星人图片路径
        self.alien_normal_image = 'src/images/new_alien2.bmp'
        self.alien_elite_image = 'src/images/new_alien.bmp'

        # 外星人射击冷却时间（随机范围，毫秒）
        self.alien_normal_shot_min = 5000
        self.alien_normal_shot_max = 8000
        self.alien_elite_shot_min = 3000
        self.alien_elite_shot_max = 6000

        # =========================================================================
        #  Boss 设置（每 N 级出现）
        # =========================================================================
        self.boss_level_interval = 5                 # Boss 出现间隔等级

        self.boss_image_scale = 1.5                  # 图片放大倍数

        self.boss_base_health = 20
        self.boss_health_increment = 5

        self.boss_base_speed = 0.8                   # 水平速度
        self.boss_speed_increment = 0.2

        self.boss_shoot_interval = 2000              # 射击间隔（毫秒）
        self.boss_bullet_speed_increment = 0.06

        self.boss_points = 5000
        self.boss_points_increment = 2000

        # 追踪弹持续时间随轮次递减
        self.boss_tracking_duration_base = 2000      # 第 1 轮（毫秒）
        self.boss_tracking_duration_decrement = 300  # 每轮减少量
        self.boss_min_tracking_duration = 500
        self.boss_min_shoot_interval = 200           # Boss 最小射击间隔

        # Boss 垂直速度 = 水平速度 * 此系数
        self.boss_vertical_speed_ratio = 0.5

        # Boss 射击间隔随轮次缩短：间隔 / (1 + (轮次-1) * 此系数)
        self.boss_shoot_interval_cycle_factor = 0.1

        # Boss 垂直移动的顶部边界
        self.boss_top_boundary = 50

        # Boss 血条设置
        self.boss_health_bar_width = 200
        self.boss_health_bar_height = 15
        self.boss_health_bar_offset_y = 20
        self.boss_health_bar_fill_color = (255, 0, 0)
        self.boss_health_bar_outline_color = (255, 255, 255)

        # Boss 发射追踪弹的横向偏移量
        self.boss_bullet_offsets = [-15, 0, 15]

        # =========================================================================
        #  追踪子弹设置（Boss 专用）
        # =========================================================================
        self.tracking_bullet_radius = 5
        self.tracking_bullet_color = (255, 0, 0)

        # =========================================================================
        #  血包设置
        # =========================================================================
        self.health_pack_size = 32
        self.health_pack_lifespan = 3000             # 自动消失时间（毫秒）
        self.health_pack_drop_chance = 0.01          # 击杀外星人掉落概率（1%）
        self.health_pack_max_lives = 5               # 飞船生命数上限
        self.health_pack_cross_color = (240, 40, 40)
        self.health_pack_highlight_color = (255, 100, 100)
        self.health_pack_blink_duration = 1500       # 闪烁效果持续时间（毫秒）
        self.health_pack_blink_interval = 200
        self.health_pack_blink_scale = 1.1

        # =========================================================================
        #  能力升级系统设置（Boss 奖励界面）
        # =========================================================================
        # 能力 #1：穿透子弹
        self.bullet_pierce_enabled = False
        self.bullet_pierce_count = 0

        # 能力 #3：额外子弹概率
        self.extra_bullet_chance = 0.0
        self.extra_bullet_base_chance = 0.20
        self.extra_bullet_increment = 0.10

        # =========================================================================
        #  UI 设置（分数板 / 按钮）
        # =========================================================================
        self.scoreboard_text_color = (30, 30, 30)
        self.scoreboard_font_size = 35
        self.scoreboard_margin_right = 20
        self.scoreboard_margin_top = 20
        self.scoreboard_level_gap = 10               # 等级文字在分数下方的间距
        self.scoreboard_ship_margin_left = 10
        self.scoreboard_ship_margin_top = 10

        self.button_width = 200
        self.button_height = 50
        self.button_color = (200, 0, 0)
        self.button_text_color = (255, 255, 255)
        self.button_font_size = 44

        # =========================================================================
        #  初始化动态（随等级变化）数值
        # =========================================================================
        self.initialize_dynamic_settings()

    # -------------------------------------------------------------------------
    #  动态设置辅助方法
    # -------------------------------------------------------------------------

    def initialize_dynamic_settings(self):
        """将所有随等级变化的数值重置为初始值。"""
        self.ship_speed = 3.0
        self.bullet_speed = 3.0
        self.alien_bullet_speed_1 = 2.5
        self.alien_bullet_speed_2 = 2.0
        self.boss_bullet_speed = 2.0

        self.alien_speed = 0.3
        self.alien_max_number = 5
        self.bullets_allowed = 3
        self.alien_points = 50

        self.bullet_pierce_enabled = False
        self.bullet_pierce_count = 0
        self.extra_bullet_chance = 0.0

        # 缓存初始外星人速度，用于射击间隔的比例计算
        self.alien_speed_initial = self.alien_speed

        self.kill_number = 0
        self.fleet_direction = 1

    def increase_speed(self):
        """等级提升时调用：线性增加所有动态数值。"""
        self.alien_max_number += self.alien_fleet_size_increment
        self.alien_bullet_speed_1 += self.alien_bullet_speed_1_increment
        self.alien_bullet_speed_2 += self.alien_bullet_speed_2_increment
        self.bullet_speed += self.bullet_speed_increment
        self.alien_speed += self.alien_speed_increment
        self.ship_speed += self.ship_speed_increment
        self.boss_bullet_speed += self.boss_bullet_speed_increment
        self.alien_points = int(self.alien_points * self.score_scale)

    def get_boss_attributes(self, level):
        """根据当前关卡计算 Boss 属性。
        返回：(血量, 速度, 得分, 追踪持续时间_毫秒)
        """
        cycle = level // self.boss_level_interval
        health = self.boss_base_health + (cycle - 1) * self.boss_health_increment
        speed = self.boss_base_speed + (cycle - 1) * self.boss_speed_increment
        points = self.boss_points + (cycle - 1) * self.boss_points_increment
        duration = self.boss_tracking_duration_base - (cycle - 1) * self.boss_tracking_duration_decrement
        if duration < self.boss_min_tracking_duration:
            duration = self.boss_min_tracking_duration
        return health, speed, points, duration
