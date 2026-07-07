import camera_logic
from player_logic import GROUND


def do(screen, game_state):
    camera_logic.draw_rect(
        screen,
        (166, 138, 101),
        (0, GROUND, game_state.width, game_state.height * 0.5),
    )
