import os

import pygame

import camera_logic


gameState = None
font = None
message = ""
timer = 0


def init(gs):
    global gameState, font, message, timer
    gameState = gs
    current_path = os.path.dirname(__file__)
    font = pygame.font.Font(os.path.join(current_path, "malgun.ttf"), 96)
    message = ""
    timer = 0


def show(text, duration=90):
    global message, timer
    message = text
    timer = duration


def do(screen):
    global timer
    if not gameState or not font or timer <= 0:
        return

    alpha = 255 if timer % 18 < 12 else 140
    outline = font.render(message, True, (0, 0, 0))
    body = font.render(message, True, (255, 230, 0))
    outline.set_alpha(alpha)
    body.set_alpha(alpha)

    center = (gameState.width * 0.5, gameState.height * 0.42)
    for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
        camera_logic.ui_blit_center(screen, outline, center[0] + dx, center[1] + dy)
    camera_logic.ui_blit_center(screen, body, center[0], center[1])
    timer -= 1
