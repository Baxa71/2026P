import random
import pygame
from config import (
    ACCENT,
    BLACK,
    CELL_SIZE,
    DARK_GRAY,
    FOOD_COLORS,
    FOOD_LIFETIME,
    FOODS_PER_LEVEL,
    GRAY,
    HEIGHT,
    HUD_BG,
    HUD_HEIGHT,
    INITIAL_SPEED,
    OBSTACLE_COLOR,
    POISON_COLOR,
    POWERUP_COLORS,
    POWERUP_EFFECT_DURATION,
    POWERUP_SPAWN_LIFETIME,
    SPEED_STEP,
    WHITE,
    WIDTH,
)


class SnakeGame:
    def __init__(self, settings, username, personal_best):
        self.settings = settings
        self.username = username
        self.personal_best = personal_best

        self.font = pygame.font.SysFont("Verdana", 16, bold=True)
        self.small_font = pygame.font.SysFont("Verdana", 12, bold=True)

        self.border_walls = self._create_border_walls()
        self.obstacles = set()
        self.snake = [(300, 320), (280, 320), (260, 320)]
        self.direction = (CELL_SIZE, 0)
        self.next_direction = self.direction

        self.score = 0
        self.level = 1
        self.game_over = False

        self.food, self.food_weight, self.food_spawn_time = self._spawn_food()
        self.poison = self._spawn_cell()

        self.powerup = None
        self.powerup_type = None
        self.powerup_spawn_time = 0
        self.next_powerup_spawn = pygame.time.get_ticks() + 4000

        self.active_effect = None
        self.effect_end_time = 0

    def _create_border_walls(self):
        walls = set()
        for x in range(0, WIDTH, CELL_SIZE):
            walls.add((x, HUD_HEIGHT))
            walls.add((x, HEIGHT - CELL_SIZE))
        for y in range(HUD_HEIGHT, HEIGHT, CELL_SIZE):
            walls.add((0, y))
            walls.add((WIDTH - CELL_SIZE, y))
        return walls

    def _occupied(self):
        occ = set(self.snake) | self.border_walls | self.obstacles
        for item in (getattr(self, "food", None), getattr(self, "poison", None), getattr(self, "powerup", None)):
            if item:
                occ.add(item)
        return occ

    def _spawn_cell(self):
        occ = self._occupied()
        while True:
            x = random.randrange(CELL_SIZE, WIDTH - CELL_SIZE, CELL_SIZE)
            y = random.randrange(HUD_HEIGHT + CELL_SIZE, HEIGHT - CELL_SIZE, CELL_SIZE)
            if (x, y) not in occ:
                return (x, y)

    def _spawn_food(self):
        return self._spawn_cell(), random.choice([1, 2, 3]), pygame.time.get_ticks()

    def _generate_obstacles(self):
        self.obstacles.clear()
        if self.level < 3:
            return

        hx, hy = self.snake[0]
        safe = set(self.snake) | {
            (hx + dx * CELL_SIZE, hy + dy * CELL_SIZE)
            for dx in range(-3, 4)
            for dy in range(-3, 4)
        }
        blocked = self._occupied() | safe
        target = min(16, (self.level - 2) * 3)
        tries = 0
        while len(self.obstacles) < target and tries < 300:
            tries += 1
            pos = (
                random.randrange(CELL_SIZE, WIDTH - CELL_SIZE, CELL_SIZE),
                random.randrange(HUD_HEIGHT + CELL_SIZE, HEIGHT - CELL_SIZE, CELL_SIZE),
            )
            if pos not in blocked:
                self.obstacles.add(pos)
                blocked.add(pos)

    def handle_key(self, key):
        moves = {
            pygame.K_UP: (0, -CELL_SIZE),
            pygame.K_DOWN: (0, CELL_SIZE),
            pygame.K_LEFT: (-CELL_SIZE, 0),
            pygame.K_RIGHT: (CELL_SIZE, 0),
        }
        if key in moves:
            nd = moves[key]
            if (nd[0] + self.direction[0], nd[1] + self.direction[1]) != (0, 0):
                self.next_direction = nd

    def get_speed(self):
        base = INITIAL_SPEED + (self.level - 1) * SPEED_STEP
        if self.active_effect == "Speed":
            return int(base * 1.5)
        if self.active_effect == "Slow":
            return max(4, int(base * 0.6))
        return base

    def update(self):
        if self.game_over:
            return

        now = pygame.time.get_ticks()

        if self.active_effect in ("Speed", "Slow") and now >= self.effect_end_time:
            self.active_effect = None

        if now - self.food_spawn_time >= FOOD_LIFETIME:
            self.food, self.food_weight, self.food_spawn_time = self._spawn_food()

        if self.powerup and now - self.powerup_spawn_time >= POWERUP_SPAWN_LIFETIME:
            self.powerup = self.powerup_type = None
            self.next_powerup_spawn = now + 5000

        if not self.powerup and now >= self.next_powerup_spawn:
            self.powerup = self._spawn_cell()
            self.powerup_type = random.choice(["Speed", "Slow", "Shield"])
            self.powerup_spawn_time = now

        self.direction = self.next_direction
        new_head = (self.snake[0][0] + self.direction[0], self.snake[0][1] + self.direction[1])

        hit_border = new_head in self.border_walls or not (
            CELL_SIZE <= new_head[0] < WIDTH - CELL_SIZE and HUD_HEIGHT + CELL_SIZE <= new_head[1] < HEIGHT - CELL_SIZE
        )
        hit_obstacle = new_head in self.obstacles
        hit_self = new_head in self.snake

        if hit_border or hit_obstacle or hit_self:
            if self.active_effect == "Shield":
                self.active_effect = None
                if hit_obstacle:
                    self.obstacles.remove(new_head)
                elif hit_border:
                    for alt in [(self.direction[1], self.direction[0]), (-self.direction[1], -self.direction[0])]:
                        cand = (self.snake[0][0] + alt[0], self.snake[0][1] + alt[1])
                        if cand not in self.border_walls and cand not in self.obstacles:
                            self.direction = self.next_direction = alt
                            new_head = cand
                            break
            else:
                self.game_over = True
                return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += self.food_weight
            self.personal_best = max(self.personal_best, self.score)
            new_level = 1 + self.score // FOODS_PER_LEVEL
            if new_level > self.level:
                self.level = new_level
                self._generate_obstacles()
            self.food, self.food_weight, self.food_spawn_time = self._spawn_food()
        elif new_head == self.poison:
            del self.snake[-3:]
            if len(self.snake) <= 1:
                self.game_over = True
                return
            self.poison = self._spawn_cell()
        else:
            self.snake.pop()

        if self.powerup and new_head == self.powerup:
            self.active_effect = self.powerup_type
            if self.powerup_type in ("Speed", "Slow"):
                self.effect_end_time = now + POWERUP_EFFECT_DURATION
            self.powerup = self.powerup_type = None
            self.next_powerup_spawn = now + 6000

    def draw(self, screen):
        screen.fill(BLACK)

        if self.settings.get("grid", True):
            for x in range(CELL_SIZE, WIDTH - CELL_SIZE, CELL_SIZE):
                pygame.draw.line(screen, DARK_GRAY, (x, HUD_HEIGHT + CELL_SIZE), (x, HEIGHT - CELL_SIZE))
            for y in range(HUD_HEIGHT + CELL_SIZE, HEIGHT - CELL_SIZE, CELL_SIZE):
                pygame.draw.line(screen, DARK_GRAY, (CELL_SIZE, y), (WIDTH - CELL_SIZE, y))

        for pos in self.border_walls:
            pygame.draw.rect(screen, GRAY, (*pos, CELL_SIZE, CELL_SIZE))

        for pos in self.obstacles:
            pygame.draw.rect(screen, OBSTACLE_COLOR, (*pos, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(screen, BLACK, (*pos, CELL_SIZE, CELL_SIZE), 1)

        food_rect = pygame.Rect(*self.food, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, FOOD_COLORS[self.food_weight], food_rect)
        w_lbl = self.small_font.render(str(self.food_weight), True, BLACK)
        screen.blit(w_lbl, w_lbl.get_rect(center=food_rect.center))

        poison_rect = pygame.Rect(*self.poison, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, POISON_COLOR, poison_rect)
        p_lbl = self.small_font.render("X", True, WHITE)
        screen.blit(p_lbl, p_lbl.get_rect(center=poison_rect.center))

        if self.powerup:
            pygame.draw.ellipse(screen, POWERUP_COLORS[self.powerup_type], (*self.powerup, CELL_SIZE, CELL_SIZE))

        body_col = tuple(self.settings.get("snake_color", [46, 204, 113]))
        head_col = tuple(max(0, c - 35) for c in body_col)
        for i, seg in enumerate(self.snake):
            pygame.draw.rect(screen, head_col if i == 0 else body_col, (*seg, CELL_SIZE, CELL_SIZE))
            if self.active_effect == "Shield" and i == 0:
                pygame.draw.rect(screen, POWERUP_COLORS["Shield"], (*seg, CELL_SIZE, CELL_SIZE), 2)

        pygame.draw.rect(screen, HUD_BG, (0, 0, WIDTH, HUD_HEIGHT))
        now = pygame.time.get_ticks()
        f_left = max(0.0, (FOOD_LIFETIME - (now - self.food_spawn_time)) / 1000.0)

        screen.blit(self.font.render(f"Score: {self.score}  PB: {self.personal_best}", True, WHITE), (12, 10))
        t_txt = self.font.render(f"Food: {f_left:.1f}s", True, ACCENT)
        screen.blit(t_txt, t_txt.get_rect(center=(WIDTH // 2 + 25, HUD_HEIGHT // 2)))
        l_txt = self.font.render(f"Lvl: {self.level}", True, WHITE)
        screen.blit(l_txt, (WIDTH - l_txt.get_width() - 12, 10))

        if self.active_effect:
            rem = max(0.0, (self.effect_end_time - now) / 1000.0)
            eff_str = "SHIELD ACTIVE" if self.active_effect == "Shield" else f"{self.active_effect.upper()}: {rem:.1f}s"
            screen.blit(self.small_font.render(eff_str, True, POWERUP_COLORS[self.active_effect]), (12, HUD_HEIGHT + 4))