import random
from pygame import Rect

TILE_SIZE, WIDTH, HEIGHT = 32, 928, 576
MENU, PLAYING, WIN, GAME_OVER = "menu", "playing", "win", "game_over"
DOOR_TOP, DOOR_BOTTOM = 7 * TILE_SIZE, 8 * TILE_SIZE
PROJECTILE_DAMAGE, PROJECTILE_SPEED, FIRE_COOLDOWN = 20, 260, 0.3
# projectile sprite points up by default, so "up" needs no rotation
FACING_ANGLES = {(0, -1): 0, (1, 0): 270, (0, 1): 180, (-1, 0): 90}
HERO_IDLE = ["hero_idle1", "hero_idle2"]
HERO_WALK = ["hero_walk1", "hero_walk2", "hero_walk3", "hero_walk4"]
SPIDER_IDLE = ["spider_idle1", "spider_idle2"]
SPIDER_WALK = ["spider_walk1", "spider_walk2", "spider_walk3", "spider_walk4"]
CRAB_IDLE = ["crab_idle1", "crab_idle2"]
CRAB_WALK = ["crab_walk1", "crab_walk2", "crab_walk3", "crab_walk4"]


def cell_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE / 2, row * TILE_SIZE + TILE_SIZE / 2)


def cells_in(col_start, col_end, row_start, row_end):
    return {
        (col, row)
        for col in range(col_start, col_end)
        for row in range(row_start, row_end)
    }


ROOMS = [
    (1, 8, 2, 14, False, True),
    (11, 18, 2, 14, True, True),
    (21, 28, 2, 14, True, False),
]
CORRIDORS = [(8, 11, 7, 9), (18, 21, 7, 9)]
WALKABLE_CELLS = set()
for col_start, col_end, row_start, row_end, _, _ in ROOMS:
    WALKABLE_CELLS |= cells_in(col_start, col_end, row_start, row_end)
for col_start, col_end, row_start, row_end in CORRIDORS:
    WALKABLE_CELLS |= cells_in(col_start, col_end, row_start, row_end)


class AnimatedActor(Actor):
    def __init__(self, idle_frames, walk_frames, col, row):
        super().__init__(idle_frames[0], cell_center(col, row))
        self.idle_frames, self.walk_frames = idle_frames, walk_frames
        self.frame_index, self.anim_timer, self.moving = 0, 0.0, False
        self.col, self.row = col, row

    def update_frame(self, dt):
        frames = self.walk_frames if self.moving else self.idle_frames
        frame_speed = 0.12 if self.moving else 0.35
        self.frame_index %= len(frames)
        self.anim_timer += dt
        if self.anim_timer >= frame_speed:
            self.anim_timer = 0.0
            self.frame_index = (self.frame_index + 1) % len(frames)
        self.image = frames[self.frame_index]

    def step_to(self, col, row, duration):
        # grid position updates instantly; only the on-screen slide is tweened
        self.col, self.row = col, row
        self.moving = True
        animate(
            self, pos=cell_center(col, row), duration=duration,
            tween="linear", on_finished=self.finish_step,
        )

    def finish_step(self):
        self.moving = False


class Player(AnimatedActor):
    def __init__(self, col, row):
        super().__init__(HERO_IDLE, HERO_WALK, col, row)
        self.max_hp = self.hp = 100
        self.move_time, self.invulnerable = 0.16, False
        self.facing, self.can_fire = (0, 1), True

    def fire(self, projectiles):
        if not self.can_fire:
            return
        arrow = Projectile(self.pos, self.facing, PROJECTILE_DAMAGE)
        projectiles.append(arrow)
        sounds.attack.play()
        self.can_fire = False
        clock.schedule_unique(self.reset_fire, FIRE_COOLDOWN)

    def reset_fire(self):
        self.can_fire = True

    def handle_input(self):
        if self.moving:
            return
        dx = keyboard.right - keyboard.left
        dy = 0 if dx else keyboard.down - keyboard.up
        if dx == 0 and dy == 0:
            return
        self.facing = (dx, dy)
        target = (self.col + dx, self.row + dy)
        if target in WALKABLE_CELLS:
            self.step_to(target[0], target[1], self.move_time)

    def take_damage(self, amount):
        if self.invulnerable:
            return
        self.hp = max(0, self.hp - amount)
        self.invulnerable = True
        sounds.hit.play()
        clock.schedule_unique(self.end_invulnerability, 1.0)

    def end_invulnerability(self):
        self.invulnerable = False


class Enemy(AnimatedActor):
    def __init__(
        self, col, row, idle_frames, walk_frames, patrol_cols, move_time,
        damage, hp,
    ):
        super().__init__(idle_frames, walk_frames, col, row)
        self.patrol_cols, self.move_time = patrol_cols, move_time
        self.damage, self.hp = damage, hp
        self.direction = random.choice([-1, 1])

    def patrol(self):
        if self.moving:
            return
        min_col, max_col = self.patrol_cols
        next_col = self.col + self.direction
        if next_col < min_col or next_col > max_col:
            self.direction *= -1
            next_col = self.col + self.direction
        self.step_to(next_col, self.row, self.move_time)

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)


class Projectile(Actor):
    def __init__(self, pos, direction, damage):
        super().__init__("projectile", pos)
        self.angle = FACING_ANGLES[direction]
        self.dx, self.dy = direction
        self.damage, self.alive = damage, True

    def move(self, dt):
        self.x += self.dx * PROJECTILE_SPEED * dt
        self.y += self.dy * PROJECTILE_SPEED * dt
        cell = (int(self.x // TILE_SIZE), int(self.y // TILE_SIZE))
        if cell not in WALKABLE_CELLS:
            self.alive = False

    def hit(self, enemies):
        for enemy in enemies:
            if self.colliderect(enemy):
                enemy.take_damage(self.damage)
                self.alive = False
                return


class Button:
    def __init__(self, rect, text, callback):
        self.rect, self.text, self.callback = rect, text, callback

    def draw(self):
        screen.draw.filled_rect(self.rect, (45, 48, 66))
        screen.draw.rect(self.rect, (210, 210, 230))
        screen.draw.text(
            self.text, center=self.rect.center, fontsize=26, color="white",
        )

    def handle_click(self, pos):
        if self.rect.collidepoint(pos):
            sounds.click.play()
            self.callback()


def start_game():
    global game_state, player, enemies, gem, projectiles
    player = Player(2, 7)
    enemies = [
        Enemy(14, 5, SPIDER_IDLE, SPIDER_WALK, (11, 17), 0.5, 12, 20),
        Enemy(24, 9, CRAB_IDLE, CRAB_WALK, (21, 27), 0.35, 18, 30),
    ]
    projectiles = []
    gem = Actor("gem_item", cell_center(24, 7))
    game_state = PLAYING


def toggle_music():
    global music_on
    music_on = not music_on
    music.play("theme") if music_on else music.stop()


def go_to_menu():
    global game_state
    game_state = MENU


music_on = True
start_game()
game_state = MENU
music_button = Button(Rect(364, 290, 200, 50), "Music On/Off", toggle_music)
menu_buttons = [
    Button(Rect(364, 220, 200, 50), "Start Game", start_game),
    music_button,
    Button(Rect(364, 360, 200, 50), "Exit", exit),
]
end_buttons = [Button(Rect(364, 340, 200, 50), "Main Menu", go_to_menu)]
if music_on:
    music.play("theme")
    music.set_volume(0.4)


def update(dt):
    global game_state
    if game_state != PLAYING:
        return
    player.handle_input()
    player.update_frame(dt)
    enemies[:] = [enemy for enemy in enemies if enemy.hp > 0]
    for enemy in enemies:
        enemy.patrol()
        enemy.update_frame(dt)
        if player.colliderect(enemy):
            player.take_damage(enemy.damage)
    projectiles[:] = [p for p in projectiles if p.alive]
    for projectile in projectiles:
        projectile.move(dt)
        projectile.hit(enemies)
    if player.hp <= 0:
        game_state = GAME_OVER
    elif player.colliderect(gem):
        sounds.coin.play()
        game_state = WIN


def on_key_down(key):
    if game_state == PLAYING and key == keys.SPACE:
        player.fire(projectiles)


def draw():
    screen.fill((18, 18, 26))
    if game_state == MENU:
        draw_menu()
    elif game_state == PLAYING:
        draw_dungeon()
    elif game_state == WIN:
        draw_end_screen("You Win!", (90, 220, 120))
    elif game_state == GAME_OVER:
        draw_end_screen("You Lose!", (220, 80, 80))


def draw_menu():
    screen.draw.text(
        "ESCAPE", center=(WIDTH // 2, 130), fontsize=54, color="white",
    )
    for button in menu_buttons:
        button.draw()
    if not music_on:
        cx, cy = music_button.rect.right - 20, music_button.rect.top
        screen.draw.filled_rect(Rect(cx - 12, cy - 4, 6, 8), "white")
        screen.draw.line((cx - 6, cy - 4), (cx - 6, cy + 4), "white")
        screen.draw.line((cx - 6, cy - 4), (cx + 1, cy - 9), "white")
        screen.draw.line((cx - 6, cy + 4), (cx + 1, cy + 9), "white")
        screen.draw.line((cx + 1, cy - 9), (cx + 1, cy + 9), "white")
        screen.draw.line((cx + 4, cy - 7), (cx + 13, cy + 7), (220, 50, 50))
        screen.draw.line((cx + 4, cy + 7), (cx + 13, cy - 7), (220, 50, 50))


def draw_dungeon():
    for col, row in WALKABLE_CELLS:
        screen.blit("tile_floor", (col * TILE_SIZE, row * TILE_SIZE))
    for col_start, col_end, row_start, row_end, gap_left, gap_right in ROOMS:
        w = (col_end - col_start) * TILE_SIZE
        h = (row_end - row_start) * TILE_SIZE
        rect = Rect(col_start * TILE_SIZE, row_start * TILE_SIZE, w, h)
        for x in range(rect.left, rect.right, TILE_SIZE):
            screen.blit("tile_wall", (x, rect.top - TILE_SIZE))
            screen.blit("tile_wall", (x, rect.bottom))
        y0, y1 = rect.top - TILE_SIZE, rect.bottom + TILE_SIZE
        for y in range(y0, y1, TILE_SIZE):
            if not (gap_left and DOOR_TOP <= y <= DOOR_BOTTOM):
                screen.blit("tile_wall", (rect.left - TILE_SIZE, y))
            if not (gap_right and DOOR_TOP <= y <= DOOR_BOTTOM):
                screen.blit("tile_wall", (rect.right, y))
    gem.draw()
    for enemy in enemies:
        enemy.draw()
    for projectile in projectiles:
        projectile.draw()
    player.draw()
    hp_text = f"HP: {player.hp}/{player.max_hp}"
    screen.draw.text(
        hp_text, bottomleft=(16, HEIGHT - 32), fontsize=28, color="white",
    )
    screen.draw.text(
        "SPACE: Fire", bottomleft=(16, HEIGHT - 8), fontsize=20, color="white",
    )


def draw_end_screen(message, color):
    screen.draw.text(
        message, center=(WIDTH // 2, 220), fontsize=54, color=color,
    )
    for button in end_buttons:
        button.draw()


def on_mouse_down(pos):
    if game_state == MENU:
        for button in menu_buttons:
            button.handle_click(pos)
    elif game_state in (WIN, GAME_OVER):
        for button in end_buttons:
            button.handle_click(pos)
