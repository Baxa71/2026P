import json
import os
import sys
import pygame

from config import ACCENT, BLACK, BTN_BG, BTN_HOVER, GRAY, HEIGHT, PANEL_BG, SETTINGS_FILE, WHITE, WIDTH
from db import get_personal_best, get_top_10, init_db, save_session
from game import SnakeGame

DEFAULT_SETTINGS = {"snake_color": [46, 204, 113], "grid": True, "sound": True}


def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = DEFAULT_SETTINGS.copy()
            data.update(json.load(f))
            return data
    except Exception:
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)


class Button:
    def __init__(self, rect, text, font, bg=BTN_BG, hover=BTN_HOVER):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.bg = bg
        self.hover = hover

    def draw(self, surf, pos):
        col = self.hover if self.rect.collidepoint(pos) else self.bg
        pygame.draw.rect(surf, col, self.rect, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.rect, 2, border_radius=8)
        lbl = self.font.render(self.text, True, WHITE)
        surf.blit(lbl, lbl.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


def center_text(surf, text, font, color, y):
    s = font.render(text, True, color)
    surf.blit(s, s.get_rect(center=(WIDTH // 2, y)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake")
    clock = pygame.time.Clock()

    fonts = {
        "title": pygame.font.SysFont("Verdana", 36, bold=True),
        "med": pygame.font.SysFont("Verdana", 20, bold=True),
        "small": pygame.font.SysFont("Verdana", 15),
        "mono": pygame.font.SysFont("Consolas", 15, bold=True),
    }

    init_db()
    settings = load_settings()
    state = "MENU"
    username = "Player1"
    typing = False
    game = None
    pb = 0
    top_rows = []

    menu_btns = {
        "play": Button((175, 250, 250, 48), "Play", fonts["med"], (39, 174, 96), (46, 204, 113)),
        "board": Button((175, 315, 250, 48), "Leaderboard", fonts["med"]),
        "settings": Button((175, 380, 250, 48), "Settings", fonts["med"]),
        "quit": Button((175, 445, 250, 48), "Quit", fonts["med"], (192, 57, 43), (231, 76, 60)),
    }

    set_btns = {
        "grid": Button((150, 140, 300, 46), "", fonts["med"]),
        "sound": Button((150, 205, 300, 46), "", fonts["med"]),
        "r": Button((150, 270, 92, 46), "", fonts["med"]),
        "g": Button((254, 270, 92, 46), "", fonts["med"]),
        "b": Button((358, 270, 92, 46), "", fonts["med"]),
        "save": Button((175, 440, 250, 48), "Save & Back", fonts["med"], (39, 174, 96), (46, 204, 113)),
    }

    back_btn = Button((190, 555, 220, 46), "Back", fonts["med"])
    over_btns = {
        "retry": Button((175, 390, 250, 48), "Retry", fonts["med"], (39, 174, 96), (46, 204, 113)),
        "menu": Button((175, 455, 250, 48), "Main Menu", fonts["med"]),
    }
    name_box = pygame.Rect(150, 175, 300, 44)

    def start_game():
        nonlocal pb, game
        pb = get_personal_best(username)
        game = SnakeGame(settings, username, pb)

    while True:
        pos = pygame.mouse.get_pos()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if state == "MENU":
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    typing = name_box.collidepoint(e.pos)
                if e.type == pygame.KEYDOWN and typing:
                    if e.key == pygame.K_RETURN:
                        typing = False
                    elif e.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif len(username) < 16 and e.unicode.isprintable():
                        username += e.unicode

                if menu_btns["play"].clicked(e):
                    start_game()
                    state = "PLAY"
                elif menu_btns["board"].clicked(e):
                    top_rows = get_top_10()
                    state = "BOARD"
                elif menu_btns["settings"].clicked(e):
                    state = "SETTINGS"
                elif menu_btns["quit"].clicked(e):
                    pygame.quit()
                    sys.exit()

            elif state == "SETTINGS":
                col = settings["snake_color"]
                if set_btns["grid"].clicked(e):
                    settings["grid"] = not settings["grid"]
                elif set_btns["sound"].clicked(e):
                    settings["sound"] = not settings["sound"]
                elif set_btns["r"].clicked(e):
                    col[0] = (col[0] + 51) % 256
                elif set_btns["g"].clicked(e):
                    col[1] = (col[1] + 51) % 256
                elif set_btns["b"].clicked(e):
                    col[2] = (col[2] + 51) % 256
                elif set_btns["save"].clicked(e):
                    save_settings(settings)
                    state = "MENU"

            elif state == "BOARD" and back_btn.clicked(e):
                state = "MENU"

            elif state == "PLAY" and e.type == pygame.KEYDOWN:
                game.handle_key(e.key)

            elif state == "OVER":
                if over_btns["retry"].clicked(e):
                    start_game()
                    state = "PLAY"
                elif over_btns["menu"].clicked(e):
                    state = "MENU"

        if state == "MENU":
            screen.fill(BLACK)
            center_text(screen, "SNAKE", fonts["title"], ACCENT, 75)
            center_text(screen, "Enter Username:", fonts["small"], GRAY, 150)
            pygame.draw.rect(screen, PANEL_BG, name_box, border_radius=6)
            pygame.draw.rect(screen, ACCENT if typing else GRAY, name_box, 2, border_radius=6)
            u_lbl = fonts["med"].render(username or "Player", True, WHITE if username else GRAY)
            screen.blit(u_lbl, u_lbl.get_rect(center=name_box.center))
            for b in menu_btns.values():
                b.draw(screen, pos)

        elif state == "SETTINGS":
            screen.fill(BLACK)
            center_text(screen, "SETTINGS", fonts["title"], ACCENT, 70)
            col = settings["snake_color"]
            set_btns["grid"].text = f"Grid: {'ON' if settings['grid'] else 'OFF'}"
            set_btns["sound"].text = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
            set_btns["r"].text = f"R:{col[0]}"
            set_btns["g"].text = f"G:{col[1]}"
            set_btns["b"].text = f"B:{col[2]}"
            for b in set_btns.values():
                b.draw(screen, pos)
            pygame.draw.rect(screen, tuple(col), (225, 345, 150, 50), border_radius=8)
            pygame.draw.rect(screen, WHITE, (225, 345, 150, 50), 2, border_radius=8)

        elif state == "BOARD":
            screen.fill(BLACK)
            center_text(screen, "LEADERBOARD (TOP 10)", fonts["title"], ACCENT, 55)
            hdr = f"{'#':<3} {'PLAYER':<14} {'SCORE':>6} {'LVL':>4} {'DATE':<16}"
            screen.blit(fonts["mono"].render(hdr, True, ACCENT), (35, 110))
            pygame.draw.line(screen, GRAY, (30, 134), (WIDTH - 30, 134), 1)
            for idx, (uname, sc, lvl, dt) in enumerate(top_rows, 1):
                row_s = f"{idx:<3} {uname[:14]:<14} {sc:>6} {lvl:>4} {dt:<16}"
                screen.blit(fonts["mono"].render(row_s, True, ACCENT if idx == 1 else WHITE), (35, 115 + idx * 36))
            back_btn.draw(screen, pos)

        elif state == "PLAY":
            game.update()
            game.draw(screen)
            if game.game_over:
                save_session(game.username, game.score, game.level)
                pb = max(pb, get_personal_best(game.username))
                state = "OVER"
            pygame.display.flip()
            clock.tick(game.get_speed())
            continue

        elif state == "OVER":
            screen.fill(BLACK)
            center_text(screen, "GAME OVER", fonts["title"], (231, 76, 60), 115)
            pygame.draw.rect(screen, PANEL_BG, (140, 175, 320, 175), border_radius=10)
            pygame.draw.rect(screen, WHITE, (140, 175, 320, 175), 2, border_radius=10)
            center_text(screen, f"Final Score: {game.score}", fonts["med"], WHITE, 215)
            center_text(screen, f"Level Reached: {game.level}", fonts["med"], WHITE, 260)
            center_text(screen, f"Personal Best: {pb}", fonts["med"], ACCENT, 305)
            for b in over_btns.values():
                b.draw(screen, pos)

        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()