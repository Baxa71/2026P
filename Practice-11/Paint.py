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


def make_square(start, end):
    # builds equal-sided square anchored at start corner
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    side = min(abs(dx), abs(dy))
    x = start[0] if dx >= 0 else start[0] - side
    y = start[1] if dy >= 0 else start[1] - side
    return pygame.Rect(x, y, side, side)


def make_right_triangle(start, end):
    # returns 3 vertices of a right triangle with 90-degree corner at (start.x, end.y)
    return [start, (start[0], end[1]), end]


def make_equilateral_triangle(start, end):
    # returns 3 vertices of an equilateral triangle with equal side lengths
    side = abs(end[0] - start[0])
    height = side * math.sqrt(3) / 2
    mid_x = (start[0] + end[0]) / 2
    base_y = start[1] + height if end[1] >= start[1] else start[1] - height
    return [(mid_x, start[1]), (start[0], base_y), (end[0], base_y)]


def make_rhombus(start, end):
    # returns 4 vertices of a rhombus centered inside the drag bounding box
    min_x, max_x = min(start[0], end[0]), max(start[0], end[0])
    min_y, max_y = min(start[1], end[1]), max(start[1], end[1])
    mid_x = (min_x + max_x) / 2
    mid_y = (min_y + max_y) / 2
    return [(mid_x, min_y), (max_x, mid_y), (mid_x, max_y), (min_x, mid_y)]


def draw_shape(surface, tool, start, end, color, border):
    # renders the selected geometric shape onto the target surface
    if tool == "rect":
        pygame.draw.rect(surface, color, make_rect(start, end), border)
    elif tool == "circle":
        r = int(math.hypot(end[0] - start[0], end[1] - start[1]))
        if r > 0:
            pygame.draw.circle(surface, color, start, r, border)
    elif tool == "square":
        pygame.draw.rect(surface, color, make_square(start, end), border)
    elif tool == "right_tri":
        pygame.draw.polygon(surface, color, make_right_triangle(start, end), border)
    elif tool == "eq_tri":
        pygame.draw.polygon(surface, color, make_equilateral_triangle(start, end), border)
    elif tool == "rhombus":
        pygame.draw.polygon(surface, color, make_rhombus(start, end), border)


def main():
    # initializes pygame, window, clock, and font
    pygame.init()
    width, height = 960, 600
    toolbar_h = 50
    bg_color = (255,255,255)

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Paint")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 13)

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

    # creates clickable toolbar buttons for all tools and clear action
    tool_buttons = [
        ("brush", "1:Brush", pygame.Rect(8, 10, 64, 30)),
        ("rect", "2:Rect", pygame.Rect(77, 10, 56, 30)),
        ("circle", "3:Circle", pygame.Rect(138, 10, 64, 30)),
        ("square", "4:Square", pygame.Rect(207, 10, 70, 30)),
        ("right_tri", "5:R-Tri", pygame.Rect(282, 10, 62, 30)),
        ("eq_tri", "6:Eq-Tri", pygame.Rect(349, 10, 68, 30)),
        ("rhombus", "7:Rhombus", pygame.Rect(422, 10, 82, 30)),
        ("eraser", "8:Eraser", pygame.Rect(509, 10, 68, 30)),
        ("clear", "Clear", pygame.Rect(582, 10, 52, 30)),
    ]

    # creates clickable color swatches on toolbar
    color_swatches = []
    for i, (rgb, _) in enumerate(palette):
        rect = pygame.Rect(646 + i * 31, 12, 26, 26)
        color_swatches.append((rgb, rect))

    # maps number keys to tools
    tool_keys = {
        pygame.K_1: "brush",
        pygame.K_2: "rect",
        pygame.K_3: "circle",
        pygame.K_4: "square",
        pygame.K_5: "right_tri",
        pygame.K_6: "eq_tri",
        pygame.K_7: "rhombus",
        pygame.K_8: "eraser",
        pygame.K_e: "eraser",
    }

    # main application loop
    while True:
        pressed = pygame.key.get_pressed()
        alt_held = pressed[pygame.K_LALT] or pressed[pygame.K_RALT]
        ctrl_held = pressed[pygame.K_LCTRL] or pressed[pygame.K_RCTRL]

        # processes keyboard and mouse events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if (event.key == pygame.K_w and ctrl_held) or (event.key == pygame.K_F4 and alt_held) or event.key == pygame.K_ESCAPE:
                    return

                # switches active tool via shortcut keys
                if event.key in tool_keys:
                    tool = tool_keys[event.key]
                elif event.key == pygame.K_BACKSPACE:
                    canvas.fill(bg_color)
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
                # scrolls mouse wheel to adjust brush or border size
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
                # commits selected geometric shape onto persistent canvas
                if tool not in ("brush", "eraser") and start_pos:
                    draw_shape(canvas, tool, start_pos, event.pos, color, max(1, radius // 2))
                drawing = False
                start_pos = None
                last_pos = None

        # renders persistent canvas to screen
        screen.blit(canvas, (0, 0))

        # renders live shape preview while dragging mouse
        if drawing and start_pos and tool not in ("brush", "eraser"):
            draw_shape(screen, tool, start_pos, pygame.mouse.get_pos(), color, max(1, radius // 2))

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
        screen.blit(size_txt, (width - 85, 16))

        # updates display and limits frame rate
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()