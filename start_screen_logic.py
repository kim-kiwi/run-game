import math
import os

import pygame

import ev


START_STATE = 4
LOBBY_STATE = 0

game_state = None
start_image = None
tap_font = None
tick = 0
music_started = False


def _asset_path(*parts):
    return os.path.join(os.path.dirname(__file__), "assets", *parts)


def init(gs):
    global game_state, start_image, tap_font, tick, music_started
    game_state = gs
    tick = 0
    music_started = False

    image_path = _asset_path("images", "start_screen.png")
    start_image = pygame.image.load(image_path).convert()

    font_path = os.path.join(os.path.dirname(__file__), "malgun.ttf")
    if not os.path.exists(font_path):
        font_path = None
    tap_font = pygame.font.Font(font_path, max(28, int(game_state.height * 0.05)))


def _play_start_music():
    global music_started
    if music_started:
        return

    music_path = _asset_path("sounds", "start_music.mp3")
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.play(-1)
    music_started = True


def _draw_start_image(screen):
    scaled_image = pygame.transform.smoothscale(start_image, (game_state.width, game_state.height))
    screen.blit(scaled_image, (0, 0))


def _draw_tap_text(screen):
    pulse = (math.sin(tick * 0.09) + 1) / 2
    alpha = int(60 + pulse * 195)
    text_surface = tap_font.render("tap to start", True, (255, 255, 255))
    text_surface.set_alpha(alpha)
    text_rect = text_surface.get_rect(center=(game_state.width // 2, int(game_state.height * 0.9)))
    screen.blit(text_surface, text_rect)


def do(screen, gs):
    global tick, music_started
    if game_state is None:
        init(gs)

    _play_start_music()
    _draw_start_image(screen)
    _draw_tap_text(screen)

    for event in ev.poll(ev.MOUSE_CLICK):
        pygame.mixer.music.fadeout(300)
        music_started = False
        ev.emit(ev.STATE_CHANGE, {"state": LOBBY_STATE})

    tick += 1
