import pygame
import random
import sys
import time
import math

def run_game():
    pygame.init()

    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dragon Flight - 龍的飛行冒險")
    clock = pygame.time.Clock()

    # ── 顏色定義 ──────────────────────────────────────────────
    BLACK        = (0,   0,   0)
    WHITE        = (255, 255, 255)
    RED          = (200,  0,   0)

    # 龍的顏色
    DRAGON_BODY  = (180,  40,  40)
    DRAGON_DARK  = (120,  20,  20)
    DRAGON_SCALE = (220,  80,  30)
    DRAGON_WING  = (140,  20,  60)
    DRAGON_WING2 = (100,  10,  40)
    DRAGON_EYE   = (255, 220,   0)
    DRAGON_FIRE1 = (255, 200,   0)
    DRAGON_FIRE2 = (255, 100,   0)
    DRAGON_FIRE3 = (255,  50,   0)
    DRAGON_BELLY = (230, 160,  80)
    DRAGON_HORN  = (200, 160,  60)

    # 管道顏色
    PIPE_GREEN   = (34,  177,  76)
    PIPE_DARK    = (17,  100,  40)
    PIPE_LIGHT   = (120, 230, 150)
    PIPE_WARN    = (255, 140,   0)
    PIPE_WARN_DK = (180,  70,   0)

    # 天空漸層顏色（由上到下）
    SKY_TOP      = (15,   5,  40)    # 深紫黑
    SKY_MID      = (40,  10,  80)    # 深紫
    SKY_BOT      = (90,  30, 130)    # 紫羅蘭

    GRAVITY      = 0.35
    JUMP_STR     = -7.5
    PLAYER_SPEED = 6
    FOV          = 300
    CENTER_X     = WIDTH  // 2
    CENTER_Y     = HEIGHT // 2
    MAX_Z        = 35

    # ── 背景元素 ──────────────────────────────────────────────
    # 星星（靜態 + 閃爍用計時器）
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT),
              random.uniform(0.5, 2.5), random.uniform(0, math.pi * 2))
             for _ in range(180)]

    # 流星
    meteors = []
    meteor_timer = 0

    # 雲朵（紫色調霧雲）
    clouds = [{"x": random.randint(0, WIDTH),
               "y": random.randint(20, HEIGHT - 60),
               "w": random.randint(80, 220),
               "h": random.randint(20, 55),
               "speed": random.uniform(0.2, 0.7),
               "alpha": random.randint(30, 80)}
              for _ in range(10)]

    # 龍的動畫計時器
    dragon_anim = 0

    # ── 背景漸層 surface ──────────────────────────────────────
    def make_gradient_bg():
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            if t < 0.5:
                t2 = t / 0.5
                r = int(SKY_TOP[0] + (SKY_MID[0] - SKY_TOP[0]) * t2)
                g = int(SKY_TOP[1] + (SKY_MID[1] - SKY_TOP[1]) * t2)
                b = int(SKY_TOP[2] + (SKY_MID[2] - SKY_TOP[2]) * t2)
            else:
                t2 = (t - 0.5) / 0.5
                r = int(SKY_MID[0] + (SKY_BOT[0] - SKY_MID[0]) * t2)
                g = int(SKY_MID[1] + (SKY_BOT[1] - SKY_MID[1]) * t2)
                b = int(SKY_MID[2] + (SKY_BOT[2] - SKY_MID[2]) * t2)
            pygame.draw.line(surf, (r, g, b), (0, y), (WIDTH, y))
        return surf

    bg_surf = make_gradient_bg()

    # ── 背景繪製函式 ──────────────────────────────────────────
    def draw_background(tick, dt):
        nonlocal meteor_timer
        screen.blit(bg_surf, (0, 0))

        # 星星（閃爍效果）
        for sx, sy, size, phase in stars:
            brightness = int(180 + 75 * math.sin(tick * 0.04 + phase))
            brightness = max(100, min(255, brightness))
            col = (brightness, brightness, min(255, brightness + 30))
            pygame.draw.circle(screen, col, (int(sx), int(sy)), max(1, int(size)))

        # 流星
        meteor_timer += 1
        if meteor_timer > 90 and random.random() < 0.04:
            meteors.append({
                "x": random.randint(0, WIDTH),
                "y": random.randint(0, HEIGHT // 3),
                "vx": random.uniform(-5, -2),
                "vy": random.uniform(2, 5),
                "life": 40
            })
            meteor_timer = 0
        for m in meteors[:]:
            m["x"] += m["vx"]
            m["y"] += m["vy"]
            m["life"] -= 1
            if m["life"] <= 0:
                meteors.remove(m)
                continue
            alpha = int(255 * m["life"] / 40)
            tail_x = int(m["x"] - m["vx"] * 6)
            tail_y = int(m["y"] - m["vy"] * 6)
            ms = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(ms, (255, 240, 180, alpha),
                             (int(m["x"]), int(m["y"])), (tail_x, tail_y), 2)
            screen.blit(ms, (0, 0))

        # 雲朵（半透明、紫色霧）
        for c in clouds:
            c["x"] -= c["speed"]
            if c["x"] + c["w"] < 0:
                c["x"] = WIDTH + c["w"]
                c["y"] = random.randint(20, HEIGHT - 60)
            cs = pygame.Surface((c["w"], c["h"]), pygame.SRCALPHA)
            base_col = (160, 80, 200, c["alpha"])
            # 多個橢圓堆疊出雲朵感
            for i in range(3):
                ex = int(c["w"] * (0.2 + i * 0.25))
                ey = int(c["h"] * 0.4)
                er = int(c["w"] * 0.35)
                pygame.draw.ellipse(cs, base_col, (ex - er // 2, ey - er // 3,
                                                    er, int(er * 0.6)))
            screen.blit(cs, (int(c["x"]), int(c["y"])))

    # ── 隧道格線（發光感） ───────────────────────────────────
    def draw_tunnel_grid():
        glow_col = (80, 40, 120)
        for (x1, y1) in [(0, 0), (WIDTH, 0), (0, HEIGHT), (WIDTH, HEIGHT)]:
            pygame.draw.line(screen, glow_col, (x1, y1), (CENTER_X, CENTER_Y), 1)
        # 額外的輔助線增加景深
        edge_pts = [(WIDTH // 4, 0), (WIDTH * 3 // 4, 0),
                    (WIDTH // 4, HEIGHT), (WIDTH * 3 // 4, HEIGHT),
                    (0, HEIGHT // 4), (0, HEIGHT * 3 // 4),
                    (WIDTH, HEIGHT // 4), (WIDTH, HEIGHT * 3 // 4)]
        dim_col = (50, 25, 80)
        for p in edge_pts:
            pygame.draw.line(screen, dim_col, p, (CENTER_X, CENTER_Y), 1)

    # ── 玩家（龍） ───────────────────────────────────────────
    class Player:
        def __init__(self):
            self.x      = 0
            self.y      = 0
            self.vel_y  = 0
            self.radius = 18
            self.X_LIMIT = 240
            self.Y_LIMIT = 180
            self.anim   = 0   # 動畫計時器

        def update(self, keys):
            if keys[pygame.K_LEFT]:  self.x -= PLAYER_SPEED
            if keys[pygame.K_RIGHT]: self.x += PLAYER_SPEED
            self.vel_y += GRAVITY
            self.y     += self.vel_y
            if self.x < -self.X_LIMIT: self.x = -self.X_LIMIT
            if self.x >  self.X_LIMIT: self.x =  self.X_LIMIT
            if self.y < -self.Y_LIMIT: self.y = -self.Y_LIMIT
            if self.y >  self.Y_LIMIT:
                self.y     =  self.Y_LIMIT
                self.vel_y = 0
            self.anim += 1

        def jump(self):
            self.vel_y = JUMP_STR

        def draw(self):
            sx = CENTER_X + int(self.x)
            sy = CENTER_Y + int(self.y)
            t  = self.anim
            is_rising = self.vel_y < 0

            # ── 翅膀拍打動畫 ──────────────────────────
            wing_beat = math.sin(t * 0.25) * 0.5 + 0.5   # 0..1
            wing_open  = int(8  + wing_beat * 22)         # 上翼展
            wing_drop  = int(6  + wing_beat * 16)         # 下翼垂

            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

            # ── 光暈 ──────────────────────────────────
            for r in range(34, 14, -4):
                a = int(18 * (1 - r / 34))
                pygame.draw.circle(surf, (255, 80, 0, a), (sx, sy), r)

            # ── 後翼（先畫，在身體之下） ──────────────
            # 左後翼
            lw_pts = [
                (sx - 10, sy - 4),
                (sx - 28 - wing_open, sy - wing_open - 10),
                (sx - 22 - wing_open, sy + wing_drop + 8),
                (sx - 8,  sy + 10),
            ]
            pygame.draw.polygon(surf, (*DRAGON_WING2, 200), lw_pts)
            # 右後翼
            rw_pts = [
                (sx + 10, sy - 4),
                (sx + 28 + wing_open, sy - wing_open - 10),
                (sx + 22 + wing_open, sy + wing_drop + 8),
                (sx + 8,  sy + 10),
            ]
            pygame.draw.polygon(surf, (*DRAGON_WING2, 200), rw_pts)

            # ── 尾巴 ──────────────────────────────────
            tail_x = sx - 20
            tail_y = sy + 8
            tail_swing = int(math.sin(t * 0.18) * 6)
            tail_pts = [
                (tail_x,       tail_y),
                (tail_x - 12,  tail_y + 8  + tail_swing),
                (tail_x - 22,  tail_y + 16 + tail_swing),
                (tail_x - 18,  tail_y + 14 + tail_swing - 6),   # 尖刺
            ]
            pygame.draw.lines(surf, DRAGON_SCALE, False, tail_pts, 4)
            # 尾尖三角
            spike_pts = [
                (tail_x - 22, tail_y + 16 + tail_swing),
                (tail_x - 26, tail_y + 22 + tail_swing),
                (tail_x - 14, tail_y + 18 + tail_swing),
            ]
            pygame.draw.polygon(surf, DRAGON_SCALE, spike_pts)

            # ── 身體 ──────────────────────────────────
            pygame.draw.ellipse(surf, DRAGON_BODY,
                                (sx - 16, sy - 10, 34, 22))
            # 腹部
            pygame.draw.ellipse(surf, DRAGON_BELLY,
                                (sx - 10, sy - 4, 22, 12))
            # 鱗片紋路
            for i in range(-8, 10, 8):
                pygame.draw.arc(surf, DRAGON_SCALE,
                                (sx + i - 5, sy - 6, 10, 10),
                                0, math.pi, 2)

            # ── 前翼（畫在身體之上） ──────────────────
            # 左前翼
            lfw_pts = [
                (sx - 8,  sy - 8),
                (sx - 30 - wing_open, sy - wing_open - 18),
                (sx - 24 - wing_open, sy + wing_drop),
                (sx - 6,  sy + 4),
            ]
            pygame.draw.polygon(surf, (*DRAGON_WING, 230), lfw_pts)
            pygame.draw.polygon(surf, (*DRAGON_WING2, 180), lfw_pts, 2)
            # 翼膜肋骨線
            for pt_end in [
                (sx - 30 - wing_open, sy - wing_open - 18),
                (sx - 20 - wing_open // 2, sy - wing_open * 3 // 4),
            ]:
                pygame.draw.line(surf, (*DRAGON_WING2, 200),
                                 (sx - 8, sy - 8), pt_end, 2)
            # 右前翼
            rfw_pts = [
                (sx + 8,  sy - 8),
                (sx + 30 + wing_open, sy - wing_open - 18),
                (sx + 24 + wing_open, sy + wing_drop),
                (sx + 6,  sy + 4),
            ]
            pygame.draw.polygon(surf, (*DRAGON_WING, 230), rfw_pts)
            pygame.draw.polygon(surf, (*DRAGON_WING2, 180), rfw_pts, 2)
            for pt_end in [
                (sx + 30 + wing_open, sy - wing_open - 18),
                (sx + 20 + wing_open // 2, sy - wing_open * 3 // 4),
            ]:
                pygame.draw.line(surf, (*DRAGON_WING2, 200),
                                 (sx + 8, sy - 8), pt_end, 2)

            # ── 頸部 ──────────────────────────────────
            pygame.draw.line(surf, DRAGON_DARK,
                             (sx + 14, sy - 8), (sx + 22, sy - 18), 8)
            pygame.draw.line(surf, DRAGON_BODY,
                             (sx + 14, sy - 8), (sx + 22, sy - 18), 6)

            # ── 頭部 ──────────────────────────────────
            hx, hy = sx + 22, sy - 18
            pygame.draw.circle(surf, DRAGON_BODY, (hx, hy), 13)
            # 吻部（口鼻）
            snout_pts = [
                (hx + 6, hy - 3),
                (hx + 18, hy - 1),
                (hx + 18, hy + 4),
                (hx + 6, hy + 5),
            ]
            pygame.draw.polygon(surf, DRAGON_SCALE, snout_pts)
            # 鼻孔
            pygame.draw.circle(surf, DRAGON_DARK, (hx + 15, hy + 1), 2)
            # 角（兩根）
            horn1 = [(hx - 2, hy - 12), (hx - 8, hy - 26), (hx + 3, hy - 14)]
            horn2 = [(hx + 4, hy - 11), (hx + 10, hy - 24), (hx + 14, hy - 12)]
            pygame.draw.polygon(surf, DRAGON_HORN, horn1)
            pygame.draw.polygon(surf, DRAGON_HORN, horn2)
            # 耳棘
            ear_pts = [(hx - 8, hy - 4), (hx - 16, hy - 12), (hx - 5, hy + 2)]
            pygame.draw.polygon(surf, DRAGON_SCALE, ear_pts)
            # 眼睛
            pygame.draw.circle(surf, DRAGON_EYE, (hx + 4, hy - 3), 5)
            pygame.draw.circle(surf, BLACK,       (hx + 5, hy - 3), 3)
            pygame.draw.circle(surf, WHITE,       (hx + 6, hy - 4), 1)

            # ── 火焰（上升時噴火） ────────────────────
            if is_rising:
                fire_x = hx + 18
                fire_y = hy
                for fi in range(6):
                    foff = random.randint(-4, 4)
                    flen = random.randint(10, 26)
                    fsize = random.randint(3, 9)
                    col = random.choice([DRAGON_FIRE1, DRAGON_FIRE2, DRAGON_FIRE3])
                    pygame.draw.ellipse(surf, (*col, 200),
                                        (fire_x + fi * 4, fire_y - fsize // 2 + foff,
                                         flen - fi * 3, fsize))
            else:
                # 輕微火星（平飛時）
                if random.random() < 0.35:
                    for _ in range(2):
                        fx = hx + 18 + random.randint(0, 8)
                        fy = hy + random.randint(-3, 3)
                        pygame.draw.circle(surf, (*DRAGON_FIRE1, 160),
                                           (fx, fy), random.randint(1, 3))

            screen.blit(surf, (0, 0))

    # ── 管道（3-D） ──────────────────────────────────────────
    class Pipe3D:
        def __init__(self, z, speed):
            self.z            = z
            self.speed        = speed
            self.pipe_length  = 2.5
            self.type         = random.choice([0, 1, 2])
            self.pipe_diameter = 100
            self.gap_size     = 165

            if self.type == 0:
                self.gap_center_x = 0
                self.gap_center_y = random.randint(-45, 45)
            elif self.type == 1:
                self.gap_center_x = random.randint(-55, 55)
                self.gap_center_y = 0
            else:
                self.gap_center_x = random.choice([-45, 45])
                self.gap_center_y = random.choice([-35, 35])

        def update(self):
            self.z -= self.speed

        def _shaded_rect(self, surface, x, y, w, h, is_vertical, is_warn, alpha):
            base_c  = PIPE_WARN  if is_warn else PIPE_GREEN
            dark_c  = PIPE_WARN_DK if is_warn else PIPE_DARK
            light_c = (255, 210, 100) if is_warn else PIPE_LIGHT
            if w <= 0 or h <= 0: return
            if is_vertical:
                for i in range(w):
                    pct = i / w
                    if pct < 0.2:
                        c = [int(dark_c[j]  + (base_c[j]  - dark_c[j])  * (pct / 0.2))           for j in range(3)]
                    elif pct < 0.5:
                        c = [int(base_c[j]  + (light_c[j] - base_c[j])  * ((pct - 0.2) / 0.3))   for j in range(3)]
                    else:
                        c = [int(light_c[j] + (dark_c[j]  - light_c[j]) * ((pct - 0.5) / 0.5))   for j in range(3)]
                    pygame.draw.rect(surface, (*c, alpha), (x + i, y, 1, h))
            else:
                for i in range(h):
                    pct = i / h
                    if pct < 0.2:
                        c = [int(dark_c[j]  + (base_c[j]  - dark_c[j])  * (pct / 0.2))           for j in range(3)]
                    elif pct < 0.5:
                        c = [int(base_c[j]  + (light_c[j] - base_c[j])  * ((pct - 0.2) / 0.3))   for j in range(3)]
                    else:
                        c = [int(light_c[j] + (dark_c[j]  - light_c[j]) * ((pct - 0.5) / 0.5))   for j in range(3)]
                    pygame.draw.rect(surface, (*c, alpha), (x, y + i, w, 1))

        def draw(self):
            if self.z + self.pipe_length <= 0.05:
                return
            z_front  = max(0.1, self.z)
            scale_f  = FOV / z_front
            v_w, v_h = 600, 460
            is_warn  = 0.15 < self.z < 1.2
            alpha    = 255
            if self.z < 1.5:
                alpha = int(60 + (max(0, self.z) / 1.5) * 195)
                if alpha > 255: alpha = 255

            pipe_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            r_f = int(self.pipe_diameter // 2 * scale_f / FOV * 15)
            current_dark  = PIPE_WARN_DK if is_warn else PIPE_DARK
            current_light = WHITE        if is_warn else PIPE_LIGHT

            if self.type == 0 or self.type == 2:
                top_gap = self.gap_center_y - self.gap_size // 2
                bot_gap = self.gap_center_y + self.gap_size // 2
                y_top_start = CENTER_Y - int(v_h // 2 * scale_f / FOV * 15)
                y_top_end   = CENTER_Y + int(top_gap   * scale_f / FOV * 15)
                self._shaded_rect(pipe_surf, CENTER_X - r_f, y_top_start,
                                  r_f * 2, y_top_end - y_top_start, True, is_warn, alpha)
                cap_h = max(6, int(15 * scale_f / FOV * 15))
                pygame.draw.rect(pipe_surf, (*current_dark,  alpha),
                                 (CENTER_X - int(r_f*1.1), y_top_end - cap_h,
                                  int(r_f * 2.2), cap_h))
                pygame.draw.rect(pipe_surf, (*current_light, alpha),
                                 (CENTER_X - int(r_f*1.1), y_top_end - cap_h,
                                  int(r_f * 2.2), cap_h), 2)
                y_bot_start = CENTER_Y + int(bot_gap   * scale_f / FOV * 15)
                y_bot_end   = CENTER_Y + int(v_h // 2  * scale_f / FOV * 15)
                self._shaded_rect(pipe_surf, CENTER_X - r_f, y_bot_start,
                                  r_f * 2, y_bot_end - y_bot_start, True, is_warn, alpha)
                pygame.draw.rect(pipe_surf, (*current_dark,  alpha),
                                 (CENTER_X - int(r_f*1.1), y_bot_start,
                                  int(r_f * 2.2), cap_h))
                pygame.draw.rect(pipe_surf, (*current_light, alpha),
                                 (CENTER_X - int(r_f*1.1), y_bot_start,
                                  int(r_f * 2.2), cap_h), 2)

            if self.type == 1 or self.type == 2:
                left_gap   = self.gap_center_x - self.gap_size // 2
                right_gap  = self.gap_center_x + self.gap_size // 2
                x_left_start = CENTER_X - int(v_w // 2  * scale_f / FOV * 15)
                x_left_end   = CENTER_X + int(left_gap  * scale_f / FOV * 15)
                self._shaded_rect(pipe_surf, x_left_start, CENTER_Y - r_f,
                                  x_left_end - x_left_start, r_f * 2, False, is_warn, alpha)
                cap_w = max(6, int(15 * scale_f / FOV * 15))
                pygame.draw.rect(pipe_surf, (*current_dark,  alpha),
                                 (x_left_end - cap_w, CENTER_Y - int(r_f*1.1),
                                  cap_w, int(r_f * 2.2)))
                pygame.draw.rect(pipe_surf, (*current_light, alpha),
                                 (x_left_end - cap_w, CENTER_Y - int(r_f*1.1),
                                  cap_w, int(r_f * 2.2)), 2)
                x_right_start = CENTER_X + int(right_gap * scale_f / FOV * 15)
                x_right_end   = CENTER_X + int(v_w // 2  * scale_f / FOV * 15)
                self._shaded_rect(pipe_surf, x_right_start, CENTER_Y - r_f,
                                  x_right_end - x_right_start, r_f * 2, False, is_warn, alpha)
                pygame.draw.rect(pipe_surf, (*current_dark,  alpha),
                                 (x_right_start, CENTER_Y - int(r_f*1.1),
                                  cap_w, int(r_f * 2.2)))
                pygame.draw.rect(pipe_surf, (*current_light, alpha),
                                 (x_right_start, CENTER_Y - int(r_f*1.1),
                                  cap_w, int(r_f * 2.2)), 2)

            screen.blit(pipe_surf, (0, 0))

        def check_collision(self, player):
            if self.z >= 0.65 or self.z <= 0.15:
                return False
            half_thick_flat = (self.pipe_diameter // 2) * 0.40
            lenient_gap     = self.gap_size // 2 - 15
            if self.type == 0 or self.type == 2:
                if (player.x + player.radius > -half_thick_flat and
                        player.x - player.radius <  half_thick_flat):
                    top_limit = self.gap_center_y - lenient_gap
                    bot_limit = self.gap_center_y + lenient_gap
                    if (player.y - player.radius < top_limit or
                            player.y + player.radius > bot_limit):
                        return True
            if self.type == 1 or self.type == 2:
                if (player.y + player.radius > -half_thick_flat and
                        player.y - player.radius <  half_thick_flat):
                    left_limit  = self.gap_center_x - lenient_gap
                    right_limit = self.gap_center_x + lenient_gap
                    if (player.x - player.radius < left_limit or
                            player.x + player.radius > right_limit):
                        return True
            return False

    # ── 粒子特效（撞擊爆炸） ──────────────────────────────────
    particles = []

    def spawn_particles(x, y):
        for _ in range(40):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 8)
            particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": random.randint(20, 50),
                "max_life": 50,
                "col": random.choice([DRAGON_FIRE1, DRAGON_FIRE2,
                                      DRAGON_FIRE3, (255, 255, 100)])
            })

    def update_draw_particles():
        for p in particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.2
            p["life"] -= 1
            if p["life"] <= 0:
                particles.remove(p)
                continue
            a    = int(255 * p["life"] / p["max_life"])
            size = max(1, int(4 * p["life"] / p["max_life"]))
            ps   = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(ps, (*p["col"], a), (size, size), size)
            screen.blit(ps, (int(p["x"]) - size, int(p["y"]) - size))

    # ── 主遊戲初始化 ─────────────────────────────────────────
    player          = Player()
    pipes           = []
    base_speed      = 0.22
    spawn_timer     = 0
    spawn_cooldown  = 145
    score           = 0
    game_over       = False
    start_time      = pygame.time.get_ticks()
    restart_triggered = False
    tick            = 0
    exploded        = False
    current_speed   = base_speed

    try:
        font_lg = pygame.font.SysFont("Microsoft JhengHei", 22, bold=True)
        font_xl = pygame.font.SysFont("Microsoft JhengHei", 55, bold=True)
    except:
        font_lg = pygame.font.SysFont(None, 26, bold=True)
        font_xl = pygame.font.SysFont(None, 60, bold=True)

    running = True
    while running:
        tick += 1
        draw_background(tick, 1)
        draw_tunnel_grid()

        keys = pygame.key.get_pressed() if not game_over else []

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE and not game_over:
                    player.jump()
                if event.key == pygame.K_r and game_over:
                    restart_triggered = True
                    running = False

        if not game_over:
            elapsed_time  = (pygame.time.get_ticks() - start_time) / 1000
            current_speed = base_speed + (elapsed_time * 0.005)
            if current_speed > 0.55: current_speed = 0.55
            current_cooldown = max(70, spawn_cooldown - int(elapsed_time * 1.2))
            player.update(keys)
            spawn_timer += 1
            if spawn_timer >= current_cooldown:
                pipes.append(Pipe3D(MAX_Z, current_speed))
                spawn_timer = 0
            pipes_to_remove = []
            for pipe in pipes:
                pipe.update()
                if pipe.check_collision(player):
                    game_over = True
                if pipe.z <= 0.15 and pipe not in pipes_to_remove:
                    score += 1
                    pipes_to_remove.append(pipe)
            for pipe in pipes_to_remove:
                if pipe in pipes:
                    pipes.remove(pipe)

        # 畫管道
        for pipe in sorted(pipes, key=lambda p: p.z, reverse=True):
            pipe.draw()

        # 龍
        player.draw()

        # 粒子特效
        if game_over and not exploded:
            sx = CENTER_X + int(player.x)
            sy = CENTER_Y + int(player.y)
            spawn_particles(sx, sy)
            exploded = True
        update_draw_particles()

        # ── UI ───────────────────────────────────────────────
        # 分數與速度框
        ui_surf = pygame.Surface((220, 65), pygame.SRCALPHA)
        pygame.draw.rect(ui_surf, (0, 0, 0, 120), (0, 0, 220, 65), border_radius=8)
        screen.blit(ui_surf, (12, 12))

        score_text = font_lg.render(f"得分 (Score): {score}", True, (255, 220, 100))
        screen.blit(score_text, (20, 20))
        spd_val    = int(current_speed * 100)
        speed_text = font_lg.render(f"速度 (Speed): {spd_val}", True, (180, 220, 255))
        screen.blit(speed_text, (20, 48))

        exit_text = font_lg.render("ESC 退出", True, (200, 180, 255))
        screen.blit(exit_text, (WIDTH - 110, 20))

        if game_over:
            # 暗色遮罩
            ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(ov, (0, 0, 0, 140), (0, 0, WIDTH, HEIGHT))
            screen.blit(ov, (0, 0))

            go_text  = font_xl.render("GAME  OVER", True, (255, 60, 60))
            sc_text  = font_lg.render(f"最終得分：{score}", True, (255, 220, 100))
            rst_text = font_lg.render("按 'R' 重新開始   /   'ESC' 退出", True, (200, 200, 255))
            screen.blit(go_text,  (CENTER_X - go_text.get_width()  // 2, CENTER_Y - 70))
            screen.blit(sc_text,  (CENTER_X - sc_text.get_width()  // 2, CENTER_Y      ))
            screen.blit(rst_text, (CENTER_X - rst_text.get_width() // 2, CENTER_Y + 40 ))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    return restart_triggered


if __name__ == "__main__":
    while True:
        should_restart = run_game()
        if should_restart:
            time.sleep(0.1)
            continue
        else:
            break
    sys.exit()
