import random
import pygame
from zombie import Zombie


class LevelManager:
    def __init__(self, gs, tile_size):
        self.gs = gs
        self.ts = tile_size
        self.level = 1
        self.flash_timer = 0.0

        self.title_font = pygame.font.SysFont(None, 78)
        self.subtitle_font = pygame.font.SysFont(None, 34)

        self.walls = self._build_walls_for_level(self.level)

    def _outer_walls(self):
        w, h = self.gs.get_width(), self.gs.get_height()
        t = 18
        return [
            pygame.Rect(0, 0, w, t),
            pygame.Rect(0, h - t, w, t),
            pygame.Rect(0, 0, t, h),
            pygame.Rect(w - t, 0, t, h),
        ]

    def _build_level_1_walls(self):
        h = self.gs.get_height()
        t = 18
        return self._outer_walls() + [
            pygame.Rect(215, 0, t, 235),
            pygame.Rect(495, 0, t, 235),
            pygame.Rect(495, 235 - t, 175, t),
            pygame.Rect(355, 360, t, h - 360),
            pygame.Rect(355, 495, 325, t),
        ]

    def _build_level_2_walls(self):
        w = self.gs.get_width()
        t = 18
        return self._outer_walls() + [
            pygame.Rect(160, 0, t, 465),
            pygame.Rect(160, 345, 225, t),
            pygame.Rect(367, 345, t, 185),
            pygame.Rect(367, 455, 285, t),
            pygame.Rect(525, 0, t, 210),
            pygame.Rect(350, 175, 193, t),
            pygame.Rect(525, 200, 145, t),
            pygame.Rect(505, 295, 24, 105),
            pygame.Rect(505, 382, w - 505, t),
            pygame.Rect(505, 555, w - 505, t),
        ]

    def _build_level_3_walls(self):
        h = self.gs.get_height()
        t = 18
        return self._outer_walls() + [
            pygame.Rect(150, 0, t, 225),
            pygame.Rect(350, 95, 24, 130),
            pygame.Rect(350, 207, 325, t),
            pygame.Rect(535, 0, t, 225),
            pygame.Rect(657, 207, t, 365),
            pygame.Rect(450, 554, 225, t),
            pygame.Rect(0, 320, 540, t),
            pygame.Rect(305, 440, 255, t),
            pygame.Rect(305, 535, t, h - 535),
        ]

    def _build_level_4_walls(self):
        w, h = self.gs.get_width(), self.gs.get_height()
        t = 18
        return self._outer_walls() + [
            pygame.Rect(155, 0, t, 125),
            pygame.Rect(0, 175, 410, t),
            pygame.Rect(375, 78, 225, t),
            pygame.Rect(465, 78, t, 235),
            pygame.Rect(595, 0, t, 145),
            pygame.Rect(595, 127, 120, t),
            pygame.Rect(700, 127, t, 170),
            pygame.Rect(140, 290, t, 250),
            pygame.Rect(700, 360, t, 180),
            pygame.Rect(140, 522, w - 140, t),
            pygame.Rect(140, 405, 170, t),
            pygame.Rect(400, 425, 300, t),
            pygame.Rect(190, 522, t, 90),
            pygame.Rect(405, 522, t, 90),
            pygame.Rect(620, 522, t, 90),
            pygame.Rect(300, 615, t, h - 615),
            pygame.Rect(500, 625, t, h - 625),
            pygame.Rect(725, 620, t, h - 620),
        ]

    def _build_level_5_walls(self):
        t = 16
        return self._outer_walls() + [
            pygame.Rect(595, 0, 20, 155),
            pygame.Rect(595, 140, 120, 15),
            pygame.Rect(65, 100, 145, 14),
            pygame.Rect(360, 55, 18, 170),
            pygame.Rect(430, 105, 115, 15),
            pygame.Rect(130, 205, 145, 15),
            pygame.Rect(565, 210, 135, 15),
            pygame.Rect(75, 275, 28, 70),
            pygame.Rect(230, 290, 28, 125),
            pygame.Rect(340, 315, 85, 14),
            pygame.Rect(488, 250, 28, 145),
            pygame.Rect(620, 310, 140, 14),
            pygame.Rect(118, 435, 100, 15),
            pygame.Rect(380, 425, 105, 15),
            pygame.Rect(648, 390, 28, 75),
            pygame.Rect(52, 540, t, 100),
            pygame.Rect(205, 542, 120, 14),
            pygame.Rect(405, 490, t, 75),
            pygame.Rect(495, 530, 170, 28),
            pygame.Rect(145, 595, 20, 75),
            pygame.Rect(325, 615, 118, 15),
            pygame.Rect(610, 635, 98, 22),
        ]

    def _build_walls_for_level(self, level_num):
        idx = (level_num - 1) % 5
        if idx == 0:
            return self._build_level_1_walls()
        elif idx == 1:
            return self._build_level_2_walls()
        elif idx == 2:
            return self._build_level_3_walls()
        elif idx == 3:
            return self._build_level_4_walls()
        return self._build_level_5_walls()

    def draw_walls(self):
        for wall in self.walls:
            pygame.draw.rect(self.gs, (185, 35, 35), wall)
            pygame.draw.rect(self.gs, (95, 15, 15), wall, 2)

    @property
    def is_flashing(self):
        return self.flash_timer > 0

    def reset(self, zombies_group, player_pos=None, flash_on_start=True):
        self.level = 1
        self.walls = self._build_walls_for_level(self.level)
        self.flash_timer = 1.2 if flash_on_start else 0.0
        zombies_group.empty()
        self.spawn_wave(zombies_group, player_pos)

    def advance(self, zombies_group, bullets_group, player_pos=None):
        self.level += 1
        self.walls = self._build_walls_for_level(self.level)
        self.flash_timer = 1.2
        bullets_group.empty()
        self.spawn_wave(zombies_group, player_pos)

    def update(self, dt):
        if self.flash_timer > 0:
            self.flash_timer = max(0.0, self.flash_timer - dt)

    def spawn_wave(self, zombies_group, player_pos=None, safe_gap=400):
        min_zombies = 3 + (self.level - 1)
        max_zombies = 8 + (self.level - 1) * 2
        count = random.randint(min_zombies, max_zombies)

        w, h = self.gs.get_width(), self.gs.get_height()
        margin = 54

        if player_pos is None:
            p_vec = pygame.math.Vector2(w - 58, 58)
        else:
            p_vec = pygame.math.Vector2(player_pos)

        min_dist = 40 + safe_gap

        for _ in range(count):
            for _attempt in range(80):
                edge = random.choice(["top", "bottom", "left", "right"])
                if edge == "top":
                    x, y = random.randint(margin, w - margin), margin
                elif edge == "bottom":
                    x, y = random.randint(margin, w - margin), h - margin
                elif edge == "left":
                    x, y = margin, random.randint(margin, h - margin)
                else:
                    x, y = w - margin, random.randint(margin, h - margin)

                if p_vec.distance_to((x, y)) < min_dist:
                    continue

                test_rect = pygame.Rect(0, 0, 44, 44)
                test_rect.center = (x, y)
                if test_rect.collidelist(self.walls) == -1:
                    zombies_group.add(Zombie(x, y))
                    break

    def draw_flash(self):
        if not self.is_flashing:
            return

        mid_x = self.gs.get_width() // 2
        mid_y = self.gs.get_height() // 2

        overlay = pygame.Surface(self.gs.get_size(), pygame.SRCALPHA)
        overlay.fill((15, 25, 15, 165))
        self.gs.blit(overlay, (0, 0))

        lvl_txt = self.title_font.render(
            f"LEVEL {self.level}", True, (110, 235, 110)
        )
        self.gs.blit(lvl_txt, lvl_txt.get_rect(center=(mid_x, mid_y - 20)))

        sub_txt = self.subtitle_font.render(
            "Get Ready!", True, (230, 230, 230)
        )
        self.gs.blit(sub_txt, sub_txt.get_rect(center=(mid_x, mid_y + 30)))