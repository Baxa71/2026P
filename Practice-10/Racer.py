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

# defines colors
RED = (255, 0, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
DARK_GOLD = (218, 165, 32)

# sets screen size and game variables
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
SPEED = 5
SCORE = 0
COINS = 0

# creates game window
DISPLAYSURF = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
DISPLAYSURF.fill(WHITE)
pygame.display.set_caption("Racer")

# sets up fonts and Game Over text
font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20)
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
        # moves enemy down and resets it at the top
        self.rect.move_ip(0, SPEED)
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
        # loads and scales coin image, or draws a fallback coin
        if os.path.exists("Coin.png"):
            self.image = pygame.image.load("Coin.png").convert_alpha()
            self.image = pygame.transform.scale(self.image, (32, 32))
        else:
            self.image = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(self.image, DARK_GOLD, (16, 16), 16)
            pygame.draw.circle(self.image, GOLD, (16, 16), 13)

        self.rect = self.image.get_rect()
        self.respawn()

    def respawn(self):
        # places coin at random X above the screen
        self.rect.center = (
            random.randint(40, SCREEN_WIDTH - 40),
            random.randint(-150, -30),
        )

    def move(self):
        # moves coin down and respawns it if missed
        self.rect.move_ip(0, SPEED)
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

# sets timer to increase speed every 1 second
INC_SPEED = pygame.USEREVENT + 1
pygame.time.set_timer(INC_SPEED, 1000)

# main game loop
while True:
    # handles speed timer and window close events
    for event in pygame.event.get():
        if event.type == INC_SPEED:
            SPEED += 0.5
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

    # checks collision between player and coin
    if pygame.sprite.spritecollideany(P1, coins):
        COINS += 1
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