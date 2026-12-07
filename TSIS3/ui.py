import pygame

WHITE = (255, 255, 255)
DARK_BG = (28, 32, 42)
PANEL_BG = (45, 52, 68)
ACCENT = (255, 200, 0)
BTN_BG = (60, 70, 92)
BTN_HOVER = (85, 98, 128)
GRAY = (160, 170, 185)
RED = (220, 70, 70)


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


def text_center(surf, text, font, color, y):
    s = font.render(text, True, color)
    surf.blit(s, s.get_rect(center=(surf.get_width() // 2, y)))


def draw_menu(surf, fonts, username, active, buttons):
    surf.fill(DARK_BG)
    pos = pygame.mouse.get_pos()
    text_center(surf, "RACER", fonts["title"], ACCENT, 70)
    text_center(surf, "Driver Name:", fonts["small"], GRAY, 135)

    box = pygame.Rect(60, 155, 280, 40)
    pygame.draw.rect(surf, PANEL_BG, box, border_radius=6)
    pygame.draw.rect(surf, ACCENT if active else GRAY, box, 2, border_radius=6)
    lbl = fonts["medium"].render(username or "Player", True, WHITE if username else GRAY)
    surf.blit(lbl, lbl.get_rect(center=box.center))

    for b in buttons.values():
        b.draw(surf, pos)
    return box


def draw_settings(surf, fonts, settings, buttons):
    surf.fill(DARK_BG)
    pos = pygame.mouse.get_pos()
    text_center(surf, "SETTINGS", fonts["title"], ACCENT, 70)
    buttons["sound"].text = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
    buttons["color"].text = f"Car: {settings['car_color']}"
    buttons["diff"].text = f"Difficulty: {settings['difficulty']}"
    for b in buttons.values():
        b.draw(surf, pos)


def draw_leaderboard(surf, fonts, entries, back_btn):
    surf.fill(DARK_BG)
    pos = pygame.mouse.get_pos()
    text_center(surf, "TOP 10", fonts["title"], ACCENT, 55)
    surf.blit(fonts["mono"].render(f"{'#':<3} {'NAME':<11} {'SCORE':>7} {'DIST':>6}", True, ACCENT), (28, 105))

    for i, e in enumerate(entries[:10], 1):
        line = f"{i:<3} {e['name'][:11]:<11} {e['score']:>7} {e['distance']:>5}m"
        surf.blit(fonts["mono"].render(line, True, ACCENT if i == 1 else WHITE), (28, 105 + i * 34))

    back_btn.draw(surf, pos)


def draw_gameover(surf, fonts, stats, buttons):
    ov = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    ov.fill((15, 15, 20, 210))
    surf.blit(ov, (0, 0))
    pos = pygame.mouse.get_pos()

    text_center(surf, "GAME OVER", fonts["title"], RED, 110)
    pygame.draw.rect(surf, PANEL_BG, (45, 165, 310, 170), border_radius=10)
    pygame.draw.rect(surf, WHITE, (45, 165, 310, 170), 2, border_radius=10)

    rows = [
        f"Score: {stats['score']}",
        f"Distance: {stats['distance']} / {stats['goal']} m",
        f"Coins: {stats['coins']}",
    ]
    for i, r in enumerate(rows):
        text_center(surf, r, fonts["medium"], WHITE, 200 + i * 45)

    for b in buttons.values():
        b.draw(surf, pos)