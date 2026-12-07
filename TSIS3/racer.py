import os
import random
import pygame
from pygame.locals import *

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
LANES = [75, 158, 242, 325]

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 215, 0)
CYAN = (0, 220, 255)
GREEN = (60, 220, 100)
PURPLE = (180, 90, 255)

COIN_COLORS = {1: (225, 145, 80, 255), 2: (210, 220, 235, 255), 3: (255, 215, 0, 255)}
CAR_TINTS = {
    "Default": None,
    "Red": (255, 90, 90, 255),
    "Blue": (90, 160, 255, 255),
    "Green": (90, 240, 130, 255),
}
DIFFICULTY = {
    "Easy": {"speed": 4.5, "enemies": 2, "hazard_cd": 2500, "goal": 1500},
    "Normal": {"speed": 5.5, "enemies": 3, "hazard_cd": 1800, "goal": 2500},
    "Hard": {"speed": 6.8, "enemies": 4, "hazard_cd": 1300, "goal": 3500},
}


def load_asset(name):
    p = os.path.join(ASSETS_DIR, name)
    return pygame.image.load(p if os.path.exists(p) else os.path.join(BASE_DIR, name))


class Player(pygame.sprite.Sprite):
    def __init__(self, color_name):
        super().__init__()
        img = pygame.transform.scale(load_asset("Player.png").convert(), (45, 95))
        img.set_colorkey(WHITE)
        tint = CAR_TINTS.get(color_name)
        if tint:
            img = img.copy()
            img.fill(tint, special_flags=pygame.BLEND_RGBA_MULT)
            img.set_colorkey(BLACK)
        self.image = img
        self.rect = self.image.get_rect(center=(LANES[1], 515))

    def move(self, mult=1.0):
        keys = pygame.key.get_pressed()
        step = int(5.5 * mult)
        if (keys[K_LEFT] or keys[K_a]) and self.rect.left > 35:
            self.rect.x -= step
        if (keys[K_RIGHT] or keys[K_d]) and self.rect.right < SCREEN_WIDTH - 35:
            self.rect.x += step


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x):
        super().__init__()
        self.image = pygame.transform.scale(load_asset("Enemy.png").convert(), (45, 95))
        self.image.set_colorkey(WHITE)
        self.rect = self.image.get_rect(center=(x, random.randint(-140, -60)))

    def update(self, speed):
        self.rect.y += int(speed)


class Coin(pygame.sprite.Sprite):
    def __init__(self, font):
        super().__init__()
        self.font = font
        self.base = load_asset("Coin.png").convert_alpha()
        self.weight = 1
        self.respawn()

    def respawn(self):
        self.weight = random.choice([1, 2, 3])
        size = {1: 24, 2: 32, 3: 40}[self.weight]
        scaled = pygame.transform.scale(self.base, (size, size))
        gray = pygame.transform.grayscale(scaled) if hasattr(pygame.transform, "grayscale") else scaled.copy()
        gray.fill(COIN_COLORS[self.weight], special_flags=pygame.BLEND_RGBA_MULT)
        self.image = gray
        lbl = self.font.render(str(self.weight), True, BLACK)
        self.image.blit(lbl, lbl.get_rect(center=(size // 2, size // 2)))
        self.rect = self.image.get_rect(center=(random.choice(LANES), random.randint(-200, -40)))

    def update(self, speed):
        self.rect.y += int(speed * 0.85)
        if self.rect.top > SCREEN_HEIGHT:
            self.respawn()


class Hazard(pygame.sprite.Sprite):
    def __init__(self, kind, x):
        super().__init__()
        self.kind = kind
        self.vx = 0
        if kind == "barrier":
            self.image = pygame.Surface((54, 20))
            self.image.fill((220, 45, 45))
        elif kind == "moving":
            self.image = pygame.Surface((50, 20))
            self.image.fill((255, 130, 0))
            self.vx = random.choice([-2, 2])
        elif kind == "oil":
            self.image = pygame.Surface((46, 34), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, (30, 30, 40, 220), (0, 0, 46, 34))
        elif kind == "boost":
            self.image = pygame.Surface((48, 55), pygame.SRCALPHA)
            self.image.fill((0, 210, 255, 140))
        self.rect = self.image.get_rect(center=(x, -50))

    def update(self, speed):
        self.rect.y += int(speed)
        if self.vx:
            self.rect.x += self.vx
            if self.rect.left <= 40 or self.rect.right >= SCREEN_WIDTH - 40:
                self.vx *= -1


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, kind, x, font):
        super().__init__()
        self.kind = kind
        self.spawn_ms = pygame.time.get_ticks()
        col = {"Nitro": CYAN, "Shield": PURPLE, "Repair": GREEN}[kind]
        self.image = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.circle(self.image, col, (16, 16), 15)
        lbl = font.render(kind[0], True, BLACK)
        self.image.blit(lbl, lbl.get_rect(center=(16, 16)))
        self.rect = self.image.get_rect(center=(x, -40))

    def update(self, speed):
        self.rect.y += int(speed * 0.8)
        if self.rect.top > SCREEN_HEIGHT or pygame.time.get_ticks() - self.spawn_ms > 7000:
            self.kill()


class RacerGame:
    def __init__(self, settings, username):
        self.settings = settings
        self.username = username or "Player"
        cfg = DIFFICULTY[settings["difficulty"]]

        self.bg = pygame.transform.scale(load_asset("AnimatedStreet.png").convert(), (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.bg_y = 0.0
        self.font = pygame.font.SysFont("Verdana", 14, bold=True)

        self.player = Player(settings["car_color"])
        self.enemies = pygame.sprite.Group()
        self.coins = pygame.sprite.Group(Coin(self.font))
        self.hazards = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()

        self.base_speed = cfg["speed"]
        self.max_enemies = cfg["enemies"]
        self.hazard_cd = cfg["hazard_cd"]
        self.goal_dist = cfg["goal"]

        self.coins_count = 0
        self.next_speedup = 5
        self.bonus = 0
        self.distance = 0.0
        self.active_pu = None
        self.pu_until = 0
        self.has_repair = False
        self.game_over = False

        self.t_enemy = 0
        self.t_hazard = 0
        self.t_pu = pygame.time.get_ticks()

    def safe_spawn(self, rect):
        if rect.colliderect(self.player.rect.inflate(40, 140)):
            return False
        for grp in (self.enemies, self.hazards, self.powerups):
            if any(rect.inflate(16, 40).colliderect(s.rect) for s in grp):
                return False
        return True

    def crash(self, target=None):
        if self.active_pu == "Shield":
            self.active_pu = None
            if target:
                target.kill()
            return
        if self.has_repair:
            self.has_repair = False
            if target:
                target.kill()
            return
        if self.settings["sound"]:
            wav = os.path.join(ASSETS_DIR, "crash.wav")
            if os.path.exists(wav):
                pygame.mixer.Sound(wav).play()
        self.game_over = True

    def score(self):
        return int(self.distance // 10) + self.coins_count * 15 + self.bonus

    def update(self):
        if self.game_over:
            return
        now = pygame.time.get_ticks()

        if self.active_pu and now >= self.pu_until:
            self.active_pu = None

        speed_mult, lat_mult = 1.0, 1.0
        for hz in list(self.hazards):
            if self.player.rect.colliderect(hz.rect):
                if hz.kind == "oil":
                    lat_mult = 0.5
                elif hz.kind == "boost":
                    speed_mult = 1.4
                elif hz.kind in ("barrier", "moving"):
                    self.crash(hz)
                    if self.game_over:
                        return

        if self.active_pu == "Nitro":
            speed_mult = max(speed_mult, 1.55)

        road_speed = self.base_speed * speed_mult
        self.bg_y = (self.bg_y + road_speed) % SCREEN_HEIGHT
        self.distance += road_speed * 0.22

        scale = min(0.5, self.distance / self.goal_dist * 0.5)
        if now - self.t_enemy > int(1300 * (1 - scale)) and len(self.enemies) < self.max_enemies + (1 if scale > 0.25 else 0):
            e = Enemy(random.choice(LANES))
            if self.safe_spawn(e.rect):
                self.enemies.add(e)
            self.t_enemy = now

        if now - self.t_hazard > int(self.hazard_cd * (1 - scale)):
            h = Hazard(random.choice(["barrier", "moving", "oil", "boost"]), random.choice(LANES))
            if self.safe_spawn(h.rect):
                self.hazards.add(h)
            self.t_hazard = now

        if now - self.t_pu > 6500 and not self.powerups:
            p = PowerUp(random.choice(["Nitro", "Shield", "Repair"]), random.choice(LANES), self.font)
            if self.safe_spawn(p.rect):
                self.powerups.add(p)
            self.t_pu = now

        self.player.move(lat_mult)
        self.hazards.update(road_speed)
        self.coins.update(road_speed)
        self.powerups.update(road_speed)

        for e in list(self.enemies):
            e.update(road_speed)
            if e.rect.top > SCREEN_HEIGHT:
                self.bonus += 5
                e.kill()

        for c in pygame.sprite.spritecollide(self.player, self.coins, False):
            self.coins_count += c.weight
            while self.coins_count >= self.next_speedup:
                self.base_speed += 0.8
                self.next_speedup += 5
            c.respawn()

        for p in pygame.sprite.spritecollide(self.player, self.powerups, True):
            self.bonus += 50
            if p.kind == "Repair":
                if self.hazards:
                    min(self.hazards, key=lambda h: abs(h.rect.y - self.player.rect.y)).kill()
                else:
                    self.has_repair = True
            else:
                self.active_pu = p.kind
                self.pu_until = now + (4000 if p.kind == "Nitro" else 15000)

        hit = pygame.sprite.spritecollideany(self.player, self.enemies)
        if hit:
            self.crash(hit)

    def draw(self, surf):
        y = int(self.bg_y)
        surf.blit(self.bg, (0, y - SCREEN_HEIGHT))
        surf.blit(self.bg, (0, y))

        self.hazards.draw(surf)
        self.coins.draw(surf)
        self.powerups.draw(surf)
        self.enemies.draw(surf)
        surf.blit(self.player.image, self.player.rect)

        if self.active_pu == "Shield":
            pygame.draw.ellipse(surf, PURPLE, self.player.rect.inflate(12, 12), 3)

        hud = pygame.Surface((SCREEN_WIDTH, 48), pygame.SRCALPHA)
        hud.fill((15, 18, 25, 185))
        surf.blit(hud, (0, 0))

        surf.blit(self.font.render(f"Score: {self.score()}", True, WHITE), (10, 5))
        c_s = self.font.render(f"Coins: {self.coins_count}", True, YELLOW)
        surf.blit(c_s, c_s.get_rect(topright=(SCREEN_WIDTH - 10, 5)))

        rem = max(0, int(self.goal_dist - self.distance))
        surf.blit(self.font.render(f"Dist: {int(self.distance)}m (Left: {rem}m)", True, GREEN), (10, 25))

        if self.active_pu:
            sec = max(0.0, (self.pu_until - pygame.time.get_ticks()) / 1000)
            txt = f"{self.active_pu}: {sec:.1f}s" if self.active_pu == "Nitro" else "Shield: ON"
            p_s = self.font.render(txt, True, CYAN if self.active_pu == "Nitro" else PURPLE)
            surf.blit(p_s, p_s.get_rect(topright=(SCREEN_WIDTH - 10, 25)))

    def stats(self):
        return {
            "username": self.username,
            "score": self.score(),
            "distance": int(self.distance),
            "goal": self.goal_dist,
            "coins": self.coins_count,
        }