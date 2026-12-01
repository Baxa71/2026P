import math
import pygame


def drawLineBetween(screen, index, start, end, width, color):
    # draws smooth line between two mouse points using interpolated circles
    dx = start[0] - end[0]
    dy = start[1] - end[1]
    iterations = max(abs(dx), abs(dy))

    if iterations == 0:
        pygame.draw.circle(screen, color, start, width)
        return

    for i in range(iterations):
        progress = 1.0 * i / iterations
        aprogress = 1 - progress
        x = int(aprogress * start[0] + progress * end[0])
        y = int(aprogress * start[1] + progress * end[1])
        pygame.draw.circle(screen, color, (x, y), width)


def make_rect(start, end):
    # builds normalized rectangle from any two drag corners
    x = min(start[0], end[0])
    y = min(start[1], end[1])
    w = abs(end[0] - start[0])
    h = abs(end[1] - start[1])
    return pygame.Rect(x, y, w, h)


def main():
    # initializes pygame, window, clock, and font
    pygame.init()
    width, height = 800, 600
    toolbar_h = 50
    bg_color = (255, 255, 255)

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Paint")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 14)

    # creates persistent canvas surface for drawings and shapes
    canvas = pygame.Surface((width, height))
    canvas.fill(bg_color)

    # sets initial brush size, tool, color, and mouse state
    radius = 8
    tool = "brush"
    color = (0, 120, 255)
    drawing = False
    start_pos = None
    last_pos = None
    step_index = 0

    # defines color palette with RGB values and keyboard shortcuts
    palette = [
        ((255, 0, 0), pygame.K_r),      # Red
        ((0, 255, 0), pygame.K_g),      # Green
        ((0, 120, 255), pygame.K_b),    # Blue
        ((255, 220, 0), pygame.K_y),    # Yellow
        ((0, 255, 255), pygame.K_c),    # Cyan
        ((255, 0, 255), pygame.K_m),    # Magenta
        ((255, 255, 255), pygame.K_w),  # White
    ]

    # creates clickable toolbar buttons for tools and clear
    tool_buttons = [
        ("brush", "1:Brush", pygame.Rect(10, 10, 75, 30)),
        ("rect", "2:Rect", pygame.Rect(92, 10, 70, 30)),
        ("circle", "3:Circle", pygame.Rect(169, 10, 75, 30)),
        ("eraser", "4:Eraser", pygame.Rect(251, 10, 75, 30)),
        ("clear", "Clear", pygame.Rect(333, 10, 60, 30)),
    ]

    # creates clickable color swatches on toolbar
    color_swatches = []
    for i, (rgb, _) in enumerate(palette):
        rect = pygame.Rect(415 + i * 34, 11, 28, 28)
        color_swatches.append((rgb, rect))

    # main application loop
    while True:
        pressed = pygame.key.get_pressed()
        alt_held = pressed[pygame.K_LALT] or pressed[pygame.K_RALT]
        ctrl_held = pressed[pygame.K_LCTRL] or pressed[pygame.K_RCTRL]

        # processes keyboard and mouse events
        for event in pygame.event.get():
            # checks window close and exit hotkeys
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w and ctrl_held:
                    return
                if event.key == pygame.K_F4 and alt_held:
                    return
                if event.key == pygame.K_ESCAPE:
                    return

                # switches active tool via number keys or E
                if event.key == pygame.K_1:
                    tool = "brush"
                elif event.key == pygame.K_2:
                    tool = "rect"
                elif event.key == pygame.K_3:
                    tool = "circle"
                elif event.key in (pygame.K_4, pygame.K_e):
                    tool = "eraser"
                elif event.key == pygame.K_BACKSPACE:
                    canvas.fill(bg_color)

                # adjusts brush radius via bracket keys
                elif event.key == pygame.K_LEFTBRACKET:
                    radius = max(1, radius - 2)
                elif event.key == pygame.K_RIGHTBRACKET:
                    radius = min(100, radius + 2)

                # selects color via letter keys
                if not ctrl_held:
                    for rgb, key in palette:
                        if event.key == key:
                            color = rgb
                            if tool == "eraser":
                                tool = "brush"

            if event.type == pygame.MOUSEBUTTONDOWN:
                # scrolls mouse wheel to change brush or border thickness
                if event.button == 4:
                    radius = min(100, radius + 2)
                elif event.button == 5:
                    radius = max(1, radius - 2)

                elif event.button == 1:
                    # handles clicks on toolbar buttons and color swatches
                    if event.pos[1] < toolbar_h:
                        for btn_tool, _, rect in tool_buttons:
                            if rect.collidepoint(event.pos):
                                if btn_tool == "clear":
                                    canvas.fill(bg_color)
                                else:
                                    tool = btn_tool
                        for rgb, rect in color_swatches:
                            if rect.collidepoint(event.pos):
                                color = rgb
                                if tool == "eraser":
                                    tool = "brush"
                    else:
                        # starts drawing on canvas area
                        drawing = True
                        start_pos = event.pos
                        last_pos = event.pos
                        if tool in ("brush", "eraser"):
                            draw_col = bg_color if tool == "eraser" else color
                            pygame.draw.circle(canvas, draw_col, event.pos, radius)

            if event.type == pygame.MOUSEMOTION and drawing:
                # draws continuous brush or eraser strokes while dragging
                if tool in ("brush", "eraser"):
                    draw_col = bg_color if tool == "eraser" else color
                    drawLineBetween(canvas, step_index, last_pos, event.pos, radius, draw_col)
                    last_pos = event.pos
                    step_index += 1

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                # commits final rectangle or circle onto persistent canvas
                end_pos = event.pos
                border = max(1, radius // 2)
                if tool == "rect" and start_pos:
                    pygame.draw.rect(canvas, color, make_rect(start_pos, end_pos), border)
                elif tool == "circle" and start_pos:
                    r = int(math.hypot(end_pos[0] - start_pos[0], end_pos[1] - start_pos[1]))
                    if r > 0:
                        pygame.draw.circle(canvas, color, start_pos, r, border)

                drawing = False
                start_pos = None
                last_pos = None

        # renders persistent canvas to screen
        screen.blit(canvas, (0, 0))

        # renders live shape preview while dragging mouse
        if drawing and start_pos:
            mouse_pos = pygame.mouse.get_pos()
            border = max(1, radius // 2)
            if tool == "rect":
                pygame.draw.rect(screen, color, make_rect(start_pos, mouse_pos), border)
            elif tool == "circle":
                r = int(math.hypot(mouse_pos[0] - start_pos[0], mouse_pos[1] - start_pos[1]))
                if r > 0:
                    pygame.draw.circle(screen, color, start_pos, r, border)

        # draws top toolbar background, tool buttons, color palette, and size label
        pygame.draw.rect(screen, (35, 39, 46), (0, 0, width, toolbar_h))
        pygame.draw.line(screen, (90, 95, 105), (0, toolbar_h), (width, toolbar_h), 2)

        for btn_tool, label, rect in tool_buttons:
            btn_bg = (70, 130, 180) if tool == btn_tool else (60, 65, 75)
            pygame.draw.rect(screen, btn_bg, rect, border_radius=5)
            txt = font.render(label, True, (255, 255, 255))
            screen.blit(txt, txt.get_rect(center=rect.center))

        for rgb, rect in color_swatches:
            pygame.draw.rect(screen, rgb, rect, border_radius=4)
            if rgb == color and tool != "eraser":
                pygame.draw.rect(screen, (255, 255, 255), rect.inflate(4, 4), 2, border_radius=5)

        size_txt = font.render(f"Size: {radius}", True, (220, 220, 220))
        screen.blit(size_txt, (width - 95, 16))

        # updates display and limits frame rate
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()