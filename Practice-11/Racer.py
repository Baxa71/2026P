import os
import random
import sys
import time
import pygame
from pygame.locals import *

# sets working directory to script folder
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# initializes pygame and clock
pygame.init()
FPS = 60
FramePerSec = pygame.time.Clock()

# defines colors and coin tint shades by weight
RED = (255, 0, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
COIN_COLORS = {
    1: (225, 145, 80, 255),   # Bronze (weight 1)
    2: (210, 220, 235, 255),  # Silver (weight 2)
    3: (255, 215, 0, 255),    # Gold (weight 3)
}

# sets screen size, speeds, and counters
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
ENEMY_SPEED = 5
COIN_SPEED = 5
SCORE = 0
COINS = 0
N_COINS = 5
next_speedup = N_COINS

# creates game window
DISPLAYSURF = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
DISPLAYSURF.fill(WHITE)
pygame.display.set_caption("Racer")

# sets up fonts and Game Over text
font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20)
font_coin = pygame.font.SysFont("Verdana", 14, bold=True)
game_over = font.render("Game Over", True, BLACK)

# loads and scales road background
background = pygame.image.load("AnimatedStreet.png").convert()
background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # loads, scales enemy car, and removes white background
        self.image = pygame.image.load("Enemy.png").convert()
        self.image = pygame.transform.scale(self.image, (45, 95))
        self.image.set_colorkey(WHITE)
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(40, SCREEN_WIDTH - 40), 0)

    def move(self):
        global SCORE
        # moves enemy down using current ENEMY_SPEED
        self.rect.move_ip(0, ENEMY_SPEED)
        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.rect.top = 0
            self.rect.center = (random.randint(40, SCREEN_WIDTH - 40), 0)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # loads, scales player car, and removes white background
        self.image = pygame.image.load("Player.png").convert()
        self.image = pygame.transform.scale(self.image, (45, 95))
        self.image.set_colorkey(WHITE)
        self.rect = self.image.get_rect()
        self.rect.center = (160, 520)

    def move(self):
        # moves player left and right inside screen borders
        pressed_keys = pygame.key.get_pressed()
        if self.rect.left > 0 and pressed_keys[K_LEFT]:
            self.rect.move_ip(-5, 0)
        if self.rect.right < SCREEN_WIDTH and pressed_keys[K_RIGHT]:
            self.rect.move_ip(5, 0)


class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # loads base coin image if available
        self.has_image = os.path.exists("Coin.png")
        if self.has_image:
            self.base_image = pygame.image.load("Coin.png").convert_alpha()
        self.weight = 1
        self.respawn()

    def respawn(self):
        # assigns random weight (1, 2, or 3) and scales coin size
        self.weight = random.choice([1, 2, 3])
        size = {1: 24, 2: 32, 3: 40}[self.weight]

        if self.has_image:
            # scales Coin.png and tints it to bronze, silver, or gold
            scaled = pygame.transform.scale(self.base_image, (size, size))
            gray = pygame.transform.grayscale(scaled) if hasattr(pygame.transform, "grayscale") else scaled.copy()
            gray.fill(COIN_COLORS[self.weight], special_flags=pygame.BLEND_RGBA_MULT)
            self.image = gray
        else:
            self.image = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(self.image, COIN_COLORS[self.weight], (size // 2, size // 2), size // 2)

        # draws coin weight number in the center
        label = font_coin.render(str(self.weight), True, BLACK)
        self.image.blit(label, label.get_rect(center=(size // 2, size // 2)))

        # places coin at random X above the screen
        self.rect = self.image.get_rect()
        self.rect.center = (
            random.randint(40, SCREEN_WIDTH - 40),
            random.randint(-150, -30),
        )

    def move(self):
        # moves coin down and respawns it if missed
        self.rect.move_ip(0, COIN_SPEED)
        if self.rect.top > SCREEN_HEIGHT:
            self.respawn()


# creates sprites and connects them into groups
P1 = Player()
E1 = Enemy()
C1 = Coin()

enemies = pygame.sprite.Group()
enemies.add(E1)

coins = pygame.sprite.Group()
coins.add(C1)

all_sprites = pygame.sprite.Group()
all_sprites.add(P1, E1, C1)

# main game loop
while True:
    # handles window close event
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    # draws background, score, and coin counters
    DISPLAYSURF.blit(background, (0, 0))
    scores = font_small.render(f"Score: {SCORE}", True, BLACK)
    DISPLAYSURF.blit(scores, (10, 10))

    coins_text = font_small.render(f"Coins: {COINS}", True, BLACK)
    coins_rect = coins_text.get_rect(topright=(SCREEN_WIDTH - 10, 10))
    DISPLAYSURF.blit(coins_text, coins_rect)

    # draws and moves all sprites
    for entity in all_sprites:
        DISPLAYSURF.blit(entity.image, entity.rect)
        entity.move()

    # adds coin weight to counter and increases enemy speed every N coins
    if pygame.sprite.spritecollideany(P1, coins):
        COINS += C1.weight
        while COINS >= next_speedup:
            ENEMY_SPEED += 1.5
            next_speedup += N_COINS
        C1.respawn()

    # checks collision between player and enemy
    if pygame.sprite.spritecollideany(P1, enemies):
        if os.path.exists("crash.wav"):
            pygame.mixer.Sound("crash.wav").play()
        time.sleep(0.5)

        DISPLAYSURF.fill(RED)
        DISPLAYSURF.blit(game_over, (30, 250))
        pygame.display.update()

        for entity in all_sprites:
            entity.kill()
        time.sleep(2)
        pygame.quit()
        sys.exit()

    # updates screen and limits FPS
    pygame.display.update()
    FramePerSec.tick(FPS)