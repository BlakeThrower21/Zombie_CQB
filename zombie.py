import pygame


class Zombie(pygame.sprite.Sprite):
    def __init__(self, x, y, size=(64, 64), speed=120):
        super().__init__()
        self.speed = speed
        self.spotted = False

        raw_img = pygame.image.load(
            r"kenney_top-down-shooter\PNG\Zombie 1\zoimbie1_hold.png"
        ).convert_alpha()
        if size is not None:
            raw_img = pygame.transform.smoothscale(raw_img, size)

        self.original_image = raw_img
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(self.rect.center)

    def chase_player(self, player_pos):
        direction = pygame.math.Vector2(player_pos) - self.pos
        if direction.length() > 0:
            direction = direction.normalize()
        return direction

    def rotate_to_player(self, player_pos):
        rel_x = player_pos[0] - self.pos.x
        rel_y = player_pos[1] - self.pos.y

        angle = pygame.math.Vector2(rel_x, rel_y).angle_to((1, 0))
        self.image = pygame.transform.rotate(self.original_image, angle)
        self.rect = self.image.get_rect(center=self.rect.center)

    def update(self, dt, gs_rect, player_pos, is_touched_by_cone=False, walls=None):
        if is_touched_by_cone:
            self.spotted = True

        if not self.spotted:
            return

        direction = self.chase_player(player_pos)
        body = pygame.Rect(0, 0, 40, 40)
        body.center = (round(self.pos.x), round(self.pos.y))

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

        self.rotate_to_player(player_pos)