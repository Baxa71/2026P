import random
import sys
import pygame

# initializes pygame and sets screen dimensions
pygame.init()
WIDTH = 600
HEIGHT = 640
HUD_HEIGHT = 40
CELL_SIZE = 20

# defines colors
BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
GREEN = (46, 204, 113)
DARK_GREEN = (39, 174, 96)
RED = (231, 76, 60)
GRAY = (127, 140, 141)
HUD_BG = (30, 39, 46)

# sets level progression and speed rules
FOODS_PER_LEVEL = 3
INITIAL_SPEED = 8
SPEED_STEP = 2

# creates display window, clock, and fonts
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 20)
game_over_font = pygame.font.SysFont("Verdana", 40)


def create_walls():
    # builds border wall coordinates around the playing area
    walls = set()
    for x in range(0, WIDTH, CELL_SIZE):
        walls.add((x, HUD_HEIGHT))
        walls.add((x, HEIGHT - CELL_SIZE))
    for y in range(HUD_HEIGHT, HEIGHT, CELL_SIZE):
        walls.add((0, y))
        walls.add((WIDTH - CELL_SIZE, y))
    return walls


def spawn_food(snake, walls):
    # generates random food position not overlapping walls or snake body
    while True:
        x = random.randrange(CELL_SIZE, WIDTH - CELL_SIZE, CELL_SIZE)
        y = random.randrange(HUD_HEIGHT + CELL_SIZE, HEIGHT - CELL_SIZE, CELL_SIZE)
        if (x, y) not in snake and (x, y) not in walls:
            return (x, y)


def draw_hud(score, level):
    # draws top status bar with score and level counters
    pygame.draw.rect(screen, HUD_BG, (0, 0, WIDTH, HUD_HEIGHT))
    score_text = font.render(f"Score: {score}", True, WHITE)
    level_text = font.render(f"Level: {level}", True, WHITE)
    screen.blit(score_text, (15, 8))
    screen.blit(level_text, (WIDTH - level_text.get_width() - 15, 8))


def game_over_screen(score, level):
    # shows final stats and waits for restart or exit
    screen.fill(BLACK)
    title = game_over_font.render("GAME OVER", True, RED)
    stats = font.render(f"Score: {score}   Level: {level}", True, WHITE)
    hint = font.render("Press R to Restart or ESC to Quit", True, GRAY)

    screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
    screen.blit(stats, stats.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10)))
    screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50)))
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


def main():
    # initializes snake body, direction, walls, food, and counters
    walls = create_walls()
    snake = [(300, 320), (280, 320), (260, 320)]
    direction = (CELL_SIZE, 0)
    next_direction = direction

    score = 0
    level = 1
    speed = INITIAL_SPEED
    food = spawn_food(snake, walls)

    # main game loop
    while True:
        # handles window close and arrow key controls
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                    next_direction = (0, -CELL_SIZE)
                elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                    next_direction = (0, CELL_SIZE)
                elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                    next_direction = (-CELL_SIZE, 0)
                elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                    next_direction = (CELL_SIZE, 0)

        # calculates next snake head position
        direction = next_direction
        new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

        # checks border exit, wall collision, and self collision
        out_of_area = (
            new_head[0] < 0
            or new_head[0] >= WIDTH
            or new_head[1] < HUD_HEIGHT
            or new_head[1] >= HEIGHT
        )
        if out_of_area or new_head in walls or new_head in snake:
            game_over_screen(score, level)
            return

        # moves snake by inserting new head
        snake.insert(0, new_head)

        # checks food pickup, updates score/level/speed, or removes tail
        if new_head == food:
            score += 1
            if score % FOODS_PER_LEVEL == 0:
                level += 1
                speed += SPEED_STEP
            food = spawn_food(snake, walls)
        else:
            snake.pop()

        # clears screen and draws HUD, walls, food, and snake
        screen.fill(BLACK)
        draw_hud(score, level)

        for wall_pos in walls:
            pygame.draw.rect(screen, GRAY, (*wall_pos, CELL_SIZE, CELL_SIZE))

        pygame.draw.rect(screen, RED, (*food, CELL_SIZE, CELL_SIZE))

        for i, segment in enumerate(snake):
            color = DARK_GREEN if i == 0 else GREEN
            pygame.draw.rect(screen, color, (*segment, CELL_SIZE, CELL_SIZE))

        # updates display and controls game speed via FPS
        pygame.display.flip()
        clock.tick(speed)


if __name__ == "__main__":
    while True:
        main()