import sys
import pygame
from pygame.locals import *

from persistence import add_score, load_leaderboard, load_settings, save_settings
from racer import CAR_TINTS, DIFFICULTY, SCREEN_HEIGHT, SCREEN_WIDTH, RacerGame
from ui import Button, draw_gameover, draw_leaderboard, draw_menu, draw_settings


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Racer")
    clock = pygame.time.Clock()

    fonts = {
        "title": pygame.font.SysFont("Verdana", 34, bold=True),
        "medium": pygame.font.SysFont("Verdana", 20, bold=True),
        "small": pygame.font.SysFont("Verdana", 15),
        "mono": pygame.font.SysFont("Consolas", 16, bold=True),
    }

    settings = load_settings()
    board = load_leaderboard()
    state = "MENU"
    username = "Player1"
    typing = False
    game = None
    last_stats = None

    colors = list(CAR_TINTS.keys())
    diffs = list(DIFFICULTY.keys())

    menu_btns = {
        "play": Button((80, 225, 240, 46), "Play", fonts["medium"], (45, 150, 85), (60, 185, 105)),
        "board": Button((80, 288, 240, 46), "Leaderboard", fonts["medium"]),
        "settings": Button((80, 351, 240, 46), "Settings", fonts["medium"]),
        "quit": Button((80, 414, 240, 46), "Quit", fonts["medium"], (170, 55, 55), (205, 70, 70)),
    }
    set_btns = {
        "sound": Button((55, 155, 290, 48), "", fonts["medium"]),
        "color": Button((55, 220, 290, 48), "", fonts["medium"]),
        "diff": Button((55, 285, 290, 48), "", fonts["medium"]),
        "back": Button((80, 390, 240, 46), "Save & Back", fonts["medium"], (45, 150, 85), (60, 185, 105)),
    }
    back_btn = Button((90, 515, 220, 44), "Back", fonts["medium"])
    over_btns = {
        "retry": Button((75, 365, 250, 46), "Retry", fonts["medium"], (45, 150, 85), (60, 185, 105)),
        "menu": Button((75, 428, 250, 46), "Main Menu", fonts["medium"]),
    }
    name_box = pygame.Rect(60, 155, 280, 40)

    while True:
        for e in pygame.event.get():
            if e.type == QUIT:
                pygame.quit()
                sys.exit()

            if state == "MENU":
                if e.type == MOUSEBUTTONDOWN and e.button == 1:
                    typing = name_box.collidepoint(e.pos)
                if e.type == KEYDOWN and typing:
                    if e.key == K_RETURN:
                        typing = False
                    elif e.key == K_BACKSPACE:
                        username = username[:-1]
                    elif len(username) < 12 and e.unicode.isprintable():
                        username += e.unicode

                if menu_btns["play"].clicked(e):
                    game = RacerGame(settings, username)
                    state = "PLAY"
                elif menu_btns["board"].clicked(e):
                    board = load_leaderboard()
                    state = "BOARD"
                elif menu_btns["settings"].clicked(e):
                    state = "SETTINGS"
                elif menu_btns["quit"].clicked(e):
                    pygame.quit()
                    sys.exit()

            elif state == "SETTINGS":
                if set_btns["sound"].clicked(e):
                    settings["sound"] = not settings["sound"]
                elif set_btns["color"].clicked(e):
                    settings["car_color"] = colors[(colors.index(settings["car_color"]) + 1) % len(colors)]
                elif set_btns["diff"].clicked(e):
                    settings["difficulty"] = diffs[(diffs.index(settings["difficulty"]) + 1) % len(diffs)]
                elif set_btns["back"].clicked(e):
                    save_settings(settings)
                    state = "MENU"

            elif state == "BOARD" and back_btn.clicked(e):
                state = "MENU"

            elif state == "OVER":
                if over_btns["retry"].clicked(e):
                    game = RacerGame(settings, username)
                    state = "PLAY"
                elif over_btns["menu"].clicked(e):
                    state = "MENU"

        if state == "MENU":
            name_box = draw_menu(screen, fonts, username, typing, menu_btns)
        elif state == "SETTINGS":
            draw_settings(screen, fonts, settings, set_btns)
        elif state == "BOARD":
            draw_leaderboard(screen, fonts, board, back_btn)
        elif state == "PLAY":
            game.update()
            game.draw(screen)
            if game.game_over:
                last_stats = game.stats()
                board = add_score(last_stats["username"], last_stats["score"], last_stats["distance"])
                state = "OVER"
        elif state == "OVER":
            game.draw(screen)
            draw_gameover(screen, fonts, last_stats, over_btns)

        pygame.display.update()
        clock.tick(60)


if __name__ == "__main__":
    main()