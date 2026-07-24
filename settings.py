class Settings:
    """储存《外星人入侵》中所有设置的类"""
     
    def __init__(self):
         """初始化游戏的静态设置"""
         # 屏幕设置
         self.screen_width = 1200
         self.screen_height = 800
         self.bg_color = (230, 230, 230)
         
         # 飞船的设置
         self.ship_limit = 3
         
         # 飞船子弹设置
         self.bullet_width = 6
         self.bullet_height = 20
         self.bullet_color = (200, 10, 10)
         self.bullets_allowed = 3
         
         # 外星人子弹设置（普通外星人用）
         self.alien_bullet_width = 3
         self.alien_bullet_height = 15
         self.alien_bullet_color = (60, 60, 60)
         
         # 外星人设置         
         self.alien_max_number = 5
         self.kill_alien_level = 15
         self.kill_number = 0
         self.fleet_direction = 1  # 保留但不影响独立逻辑
         
         # ===== 线性速度增量（每级增加量）=====
         self.ship_speed_increment = 0.24
         self.bullet_speed_increment = 0.24
         self.alien_speed_increment = 0.024
         self.alien_bullet_speed_1_increment = 0.2
         self.alien_bullet_speed_2_increment = 0.16
         self.boss_bullet_speed_increment = 0.06
         
         # 外星人分数提高速度（仍用乘法，保持指数增长）
         self.score_scale = 1.5
         
         # ===== Boss 相关静态设置 =====
         self.boss_base_health = 20
         self.boss_health_increment = 5
         self.boss_base_speed = 0.8
         self.boss_speed_increment = 0.2
         self.boss_shoot_interval = 2000       # 射击间隔（毫秒），不随等级变化（或可单独线性）
         self.boss_bullet_speed = 2
         self.boss_points = 5000
         self.boss_points_increment = 2000
         
         # 追踪子弹持续时间（毫秒），等级5时为2000ms，每增加5级减少100ms
         self.boss_tracking_duration_base = 2000
         self.boss_tracking_duration_decrement = 300
         
         self.initialize_dynamic_settings()
         
    def initialize_dynamic_settings(self):
        """初始化随游戏进行而变化的设置（初始值）"""
        self.ship_speed = 3
        self.bullet_speed = 3
        self.alien_bullet_speed_1 = 2.5
        self.alien_bullet_speed_2 = 2
        self.alien_speed = 0.3
        self.alien_max_number = 5
        
        # 储存初始速度，用于外星人射击间隔的比例计算
        self.alien_speed_initial = self.alien_speed
        
        # 计分设置
        self.alien_points = 50
        
    def increase_speed(self):
        """线性提高速度设置的值（加法），外星人分数乘法提高"""
        self.alien_max_number += 1
        self.alien_bullet_speed_1 += self.alien_bullet_speed_1_increment
        self.alien_bullet_speed_2 += self.alien_bullet_speed_2_increment
        self.bullet_speed += self.bullet_speed_increment
        self.alien_points = int(self.alien_points * self.score_scale)
        self.alien_speed += self.alien_speed_increment
        self.ship_speed += self.ship_speed_increment
        self.boss_bullet_speed += self.boss_bullet_speed_increment
    
    def get_boss_attributes(self, level):
        """根据当前等级（5的倍数）计算Boss的血量、速度、得分、追踪时间"""
        cycle = level // 5
        health = self.boss_base_health + (cycle - 1) * self.boss_health_increment
        speed = self.boss_base_speed + (cycle - 1) * self.boss_speed_increment
        points = self.boss_points + (cycle - 1) * self.boss_points_increment
        tracking_duration = max(500, self.boss_tracking_duration_base - (cycle - 1) * self.boss_tracking_duration_decrement)
        return health, speed, points, tracking_duration