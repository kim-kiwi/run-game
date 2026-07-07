import os

import pygame

import boss_logic
import camera_logic
from utils import GameState


gameState = None
sword_img = None

BAR_WIDTH = 320
BAR_HEIGHT = 26
ICON_SIZE = 54


def init(gs: GameState):
    global gameState, sword_img
    gameState = gs
    image_path = os.path.join(os.path.dirname(__file__), "assets", "images", "sword.png")
    sword_img = pygame.image.load(image_path).convert_alpha()
    sword_img = pygame.transform.smoothscale(sword_img, (ICON_SIZE, ICON_SIZE))


def do(screen):
    if not gameState or not boss_logic.has_boss():
        return

    hp = boss_logic.get_boss_hp()
    max_hp = boss_logic.get_boss_max_hp()
    ratio = 0 if max_hp <= 0 else max(0.0, min(1.0, hp / max_hp))

    bar_left = gameState.width - BAR_WIDTH - 84
    bar_top = gameState.height - 68

    camera_logic.ui_draw_rect(
        screen,
        (20, 20, 24),
        (bar_left, bar_top, BAR_WIDTH, BAR_HEIGHT),
        border_radius=12,
    )
    camera_logic.ui_draw_rect(
        screen,
        (220, 60, 60),
        (bar_left, bar_top, BAR_WIDTH * ratio, BAR_HEIGHT),
        border_radius=12,
    )
    camera_logic.ui_draw_rect(
        screen,
        (0, 0, 0),
        (bar_left, bar_top, BAR_WIDTH, BAR_HEIGHT),
        width=2,
        border_radius=12,
    )

    if sword_img:
        camera_logic.ui_blit_center(screen, sword_img, gameState.width - 42, gameState.height - 55)
