import math
import pygame


class Shooter(pygame.sprite.Sprite):
    def __init__(self, x, y, size=(64, 64), speed=250, cone_radius=315, cone_color=(255, 255, 180, 55)):
        super().__init__()
        self.speed = speed
        self.cone_radius = cone_radius
        self.cone_color = cone_color
        self.half_arc = math.pi / 8  # Total spread = pi / 4
        self.aim_dir = pygame.math.Vector2(1, 0)

        # Put your character's file path right here:
        raw_img = pygame.image.load(r"kenney_top-down-shooter\PNG\Hitman 1\hitman1_gun.png").convert_alpha()
        if size is not None:
            raw_img = pygame.transform.smoothscale(raw_img, size)

        self.original_image = raw_img
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(self.rect.center)

    def handle_input(self):
        keys = pygame.key.get_pressed()
        direction = pygame.math.Vector2(0, 0)

        if keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_s]:
            direction.y += 1

        if direction.length() > 0:
            direction = direction.normalize()

        return direction

    def rotate_to_mouse(self, gs_offset=(19, 0)):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        rel_x = (mouse_x - gs_offset[0]) - self.pos.x
        rel_y = (mouse_y - gs_offset[1]) - self.pos.y

        aim_vec = pygame.math.Vector2(rel_x, rel_y)
        if aim_vec.length() > 0:
            self.aim_dir = aim_vec.normalize()

        angle = aim_vec.angle_to((1, 0))
        self.image = pygame.transform.rotate(self.original_image, angle)
        self.rect = self.image.get_rect(center=self.rect.center)

    def _raycast_distance(self, angle, walls):
        """Finds the distance along a ray before hitting any wall, capped at cone_radius."""
        end_x = self.pos.x + math.cos(angle) * self.cone_radius
        end_y = self.pos.y + math.sin(angle) * self.cone_radius
        end_pt = (end_x, end_y)

        if not walls:
            return end_pt

        closest_dist_sq = self.cone_radius ** 2
        closest_pt = end_pt
        start_pt = (self.pos.x, self.pos.y)

        for wall in walls:
            clipped = wall.clipline(start_pt, end_pt)
            if clipped:
                hit_x, hit_y = clipped[0]
                dist_sq = (hit_x - self.pos.x) ** 2 + (hit_y - self.pos.y) ** 2
                if dist_sq < closest_dist_sq:
                    closest_dist_sq = dist_sq
                    closest_pt = (hit_x, hit_y)

        return closest_pt

    def draw_cone(self, surface, walls=None):
        """Draws the pi/4 flashlight cone onto surface, clipped cleanly against walls."""
        aim_angle = math.atan2(self.aim_dir.y, self.aim_dir.x)
        points = [(self.pos.x, self.pos.y)]
        steps = 36

        for i in range(steps + 1):
            angle = (aim_angle - self.half_arc) + (2 * self.half_arc * i / steps)
            points.append(self._raycast_distance(angle, walls))

        cone_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(cone_surf, self.cone_color, points)
        surface.blit(cone_surf, (0, 0))

    def is_in_cone(self, target_pos, walls=None, padding=24):
        """Returns True if target_pos is inside the front pi/4 sector and not blocked by walls."""
        to_target = pygame.math.Vector2(target_pos) - self.pos
        dist = to_target.length()

        if dist == 0:
            return True
        if dist > self.cone_radius + padding:
            return False

        dot = max(-1.0, min(1.0, self.aim_dir.dot(to_target.normalize())))
        angle_diff = math.acos(dot)
        if angle_diff > self.half_arc:
            return False

        # Block line-of-sight if any wall intersects the segment from player to zombie
        if walls:
            start_pt = (self.pos.x, self.pos.y)
            end_pt = (target_pos[0], target_pos[1])
            for wall in walls:
                if wall.clipline(start_pt, end_pt):
                    return False

        return True

    def update(self, dt, gs_rect, gs_offset=(19, 0), walls=None):
        direction = self.handle_input()
        body = pygame.Rect(0, 0, 40, 40)
        body.center = (round(self.pos.x), round(self.pos.y))

        # Move X and resolve wall collisions
        self.pos.x += direction.x * self.speed * dt
        body.centerx = round(self.pos.x)
        if walls:
            for wall in walls:
                if body.colliderect(wall):
                    if direction.x > 0:
                        body.right = wall.left
                    elif direction.x < 0:
                        body.left = wall.right
                    self.pos.x = float(body.centerx)

        # Move Y and resolve wall collisions
        self.pos.y += direction.y * self.speed * dt
        body.centery = round(self.pos.y)
        if walls:
            for wall in walls:
                if body.colliderect(wall):
                    if direction.y > 0:
                        body.bottom = wall.top
                    elif direction.y < 0:
                        body.top = wall.bottom
                    self.pos.y = float(body.centery)

        body.clamp_ip(gs_rect)
        self.pos = pygame.math.Vector2(body.center)
        self.rect.center = body.center

        self.rotate_to_mouse(gs_offset)