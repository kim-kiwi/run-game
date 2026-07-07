import pygame

import camera_logic
from utils import GameState

MAX_HP = 300
BAR_WIDTH = 320
BAR_HEIGHT = 26
BAR_LEFT = 36
BAR_TOP = 36

gameState = None
def init(gs: GameState):
    global gameState
    gameState = gs

def do(screen):
    if not gameState or not gameState.plr:
        return
    ratio = max(0.0, min(1.0, gameState.plr.hp / MAX_HP))

    camera_logic.ui_draw_rect(
        screen,
        (20, 20, 24),
        (BAR_LEFT, BAR_TOP, BAR_WIDTH, BAR_HEIGHT),
        border_radius=12,
    )
    camera_logic.ui_draw_rect(
        screen,
        (220, 60, 60),
        (BAR_LEFT, BAR_TOP, BAR_WIDTH * ratio, BAR_HEIGHT),
        border_radius=12,
    )
    camera_logic.ui_draw_rect(
        screen,
        (0, 0, 0),
        (BAR_LEFT, BAR_TOP, BAR_WIDTH, BAR_HEIGHT),
        width=2,
        border_radius=12,
    )
