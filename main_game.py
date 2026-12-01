import random
import pygame
from shooter import Shooter
from bullet import Bullet
from level import LevelManager

pygame.init()
pygame.mixer.init()
ts = 64
size = (870, 704)
screen = pygame.display.set_mode(size)
gs = pygame.Surface((832, 704))
pygame.display.set_caption('Zombie CQB')
background = (69, 65, 65)

death_sfx = pygame.mixer.Sound("zombie_death.mp3")
pistol_sfx = pygame.mixer.Sound("pistol.mp3")
pygame.mixer.music.load("background.mp3")
pygame.mixer.music.set_volume(0.4)
pygame.mixer.music.play(-1)

grass = pygame.image.load(
    r"kenney_top-down-shooter\PNG\Tiles\tile_06.png"
).convert()
for x in range(0, 13):
    for y in range(0, 11):
        gs.blit(grass, (x * ts, y * ts))

mid_x = gs.get_width() // 2
mid_y = gs.get_height() // 2

title_font = pygame.font.SysFont(None, 78)
subtitle_font = pygame.font.SysFont(None, 34)
button_font = pygame.font.SysFont(None, 42)
hud_font = pygame.font.SysFont(None, 32)

menu_button = pygame.Rect(0, 0, 240, 60)
menu_button.center = (size[0] // 2, mid_y + 70)

spawn_x = gs.get_width() - 18 - 20 - 20
spawn_y = 18 + 20 + 20

player = Shooter(spawn_x, spawn_y)
player_group = pygame.sprite.Group(player)

zombies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
levels = LevelManager(gs, ts)

MAX_LEVELS = 5
score = 0
flash_timer = 0.0
blood_spatters = []


def create_blood_spatter():
    surf = pygame.Surface((76, 76), pygame.SRCALPHA)
    px = 3
    cx, cy = 38, 38
    main_red = (195, 16, 18)
    dark_red = (150, 10, 12)

    for gx in range(-11, 12):
        for gy in range(-11, 12):
            dist = (gx * gx + gy * gy) ** 0.5
            r_ok = random.random() < 0.62
            if dist <= 4.3 or (dist <= 6.8 and r_ok):
                c = dark_red if dist > 5.0 else main_red
                rx = cx + gx * px
                ry = cy + gy * px
                pygame.draw.rect(surf, c, (rx, ry, px, px))

    for _ in range(38):
        ang = random.uniform(0, 6.283)
        rad = random.uniform(21, 35)
        v = pygame.math.Vector2(1, 0).rotate_rad(ang)
        rx = (int(cx + rad * v.x) // px) * px
        ry = (int(cy + rad * v.y) // px) * px
        pygame.draw.rect(surf, main_red, (rx, ry, px, px))

    rot = random.choice([0, 90, 180, 270])
    return pygame.transform.rotate(surf, rot)


def start_new_game():
    global score, flash_timer
    score = 0
    flash_timer = 0.0
    blood_spatters.clear()
    player.pos = pygame.math.Vector2(spawn_x, spawn_y)
    player.rect.center = (spawn_x, spawn_y)
    bullets.empty()
    levels.reset(zombies, player.pos, flash_on_start=True)


def draw_button(label, base_col, hover_col):
    m_pos = pygame.mouse.get_pos()
    hov = menu_button.collidepoint(m_pos)
    col = hover_col if hov else base_col
    pygame.draw.rect(screen, col, menu_button, border_radius=10)
    pygame.draw.rect(screen, (230, 230, 230), menu_button, 2, border_radius=10)
    txt = button_font.render(label, True, (255, 255, 255))
    screen.blit(txt, txt.get_rect(center=menu_button.center))


def draw_start_screen():
    ov = pygame.Surface(gs.get_size(), pygame.SRCALPHA)
    ov.fill((20, 20, 25, 175))
    gs.blit(ov, (0, 0))

    t = title_font.render("ZOMBIE CQB", True, (240, 240, 240))
    gs.blit(t, t.get_rect(center=(mid_x, mid_y - 90)))

    c = subtitle_font.render("Move: WASD   |   Aim & Shoot: Mouse", True, (200, 200, 200))
    gs.blit(c, c.get_rect(center=(mid_x, mid_y - 20)))

    screen.fill(background)
    screen.blit(gs, (19, 0))
    draw_button("PLAY", (65, 135, 65), (90, 170, 90))


def draw_you_won_screen():
    player_group.draw(gs)

    ov = pygame.Surface(gs.get_size(), pygame.SRCALPHA)
    ov.fill((15, 35, 20, 195))
    gs.blit(ov, (0, 0))

    t = title_font.render("YOU WON!", True, (110, 240, 125))
    gs.blit(t, t.get_rect(center=(mid_x, mid_y - 90)))

    msg = f"All {MAX_LEVELS} Levels  |  Kills: {score}"
    s = subtitle_font.render(msg, True, (235, 235, 235))
    gs.blit(s, s.get_rect(center=(mid_x, mid_y - 20)))

    screen.fill(background)
    screen.blit(gs, (19, 0))
    draw_button("PLAY AGAIN", (65, 135, 65), (90, 170, 90))


def draw_game_over_screen():
    bullets.draw(gs)
    player_group.draw(gs)
    zombies.draw(gs)

    ov = pygame.Surface(gs.get_size(), pygame.SRCALPHA)
    if flash_timer > 0:
        ov.fill((220, 30, 30, 210))
    else:
        ov.fill((35, 10, 10, 195))
    gs.blit(ov, (0, 0))

    t = title_font.render("GAME OVER", True, (245, 75, 75))
    gs.blit(t, t.get_rect(center=(mid_x, mid_y - 90)))

    msg = f"Level {levels.level}  |  Kills: {score}"
    s = subtitle_font.render(msg, True, (235, 235, 235))
    gs.blit(s, s.get_rect(center=(mid_x, mid_y - 20)))

    screen.fill(background)
    screen.blit(gs, (19, 0))
    draw_button("PLAY AGAIN", (150, 50, 50), (190, 70, 70))
clock = pygame.time.Clock()
gs_rect = gs.get_rect()
game_state = "start"

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        if game_state in ("start", "game_over", "you_won"):
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if menu_button.collidepoint(e.pos):
                    start_new_game()
                    game_state = "playing"
            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    start_new_game()
                    game_state = "playing"

        elif game_state == "playing":
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not levels.is_flashing:
                mx, my = pygame.mouse.get_pos()
                bullets.add(Bullet(player.pos, (mx - 19, my)))
                pistol_sfx.play()

    for x in range(0, 13):
        for y in range(0, 11):
            gs.blit(grass, (x * ts, y * ts))

    for sp_img, sp_rect in blood_spatters:
        gs.blit(sp_img, sp_rect)

    levels.draw_walls()

    if game_state == "start":
        draw_start_screen()

    elif game_state == "playing":
        if levels.is_flashing:
            levels.update(dt)
        else:
            walls = levels.walls
            player_group.update(dt, gs_rect, (19, 0), walls)
            for z in zombies:
                lit = player.is_in_cone(z.pos, walls)
                z.update(dt, gs_rect, player.pos, lit, walls)
            bullets.update(dt, gs_rect)

            for b in list(bullets):
                if b.rect.collidelist(walls) != -1:
                    b.kill()

            hits = pygame.sprite.groupcollide(bullets, zombies, True, True)
            for dead_list in hits.values():
                for dead in dead_list:
                    death_sfx.play()
                    sp = create_blood_spatter()
                    sp_r = sp.get_rect(center=dead.rect.center)
                    blood_spatters.append((sp, sp_r))
                score += len(dead_list)

            hit_player = False
            for z in zombies:
                if player.pos.distance_to(z.pos) < 24:
                    hit_player = True
                    break

            if hit_player:
                flash_timer = 0.25
                game_state = "game_over"

            elif len(zombies) == 0:
                blood_spatters.clear()
                if levels.level >= MAX_LEVELS:
                    bullets.empty()
                    game_state = "you_won"
                else:
                    player.pos = pygame.math.Vector2(spawn_x, spawn_y)
                    player.rect.center = (spawn_x, spawn_y)
                    levels.advance(zombies, bullets, player.pos)

        player.draw_cone(gs, levels.walls)
        bullets.draw(gs)
        player_group.draw(gs)
        for z in zombies:
            if z.spotted:
                gs.blit(z.image, z.rect)

        hud_msg = f"Level: {levels.level}/{MAX_LEVELS}  |  Kills: {score}"
        hud_surf = hud_font.render(hud_msg, True, (255, 255, 255))
        gs.blit(hud_surf, (24, 22))

        levels.draw_flash()

        screen.fill(background)
        screen.blit(gs, (19, 0))

    elif game_state == "you_won":
        draw_you_won_screen()

    elif game_state == "game_over":
        if flash_timer > 0:
            flash_timer -= dt
        draw_game_over_screen()

    pygame.display.flip()

pygame.quit()