import os

import pygame

import player_logic


gameState = None
images = {}
scaled_images = {}

GROUND_Y = 800


def init(gs):
    global gameState, images, scaled_images
    gameState = gs
    images = {}
    scaled_images = {}


def player_rect():
    plr = gameState.plr
    size = player_logic.PLR_SIZE_BY_STATE[plr.state]
    offset = player_logic.PLR_OFFSET_BY_STATE[plr.state]
    center = plr.pos + offset
    return pygame.Rect(
        center.x - size.x * 0.5,
        center.y - size.y * 0.5,
        size.x,
        size.y,
    )


def hit_rect(center_x, center_y, width, height):
    return pygame.Rect(center_x - width * 0.5, center_y - height * 0.5, width, height)


def is_sliding():
    return gameState.plr.state == player_logic.State.SLIDE


def load_image(path, size, label):
    if os.path.exists(path):
        return pygame.image.load(path).convert_alpha()

    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill((230, 80, 80, 230))
    pygame.draw.rect(surf, (40, 40, 40), surf.get_rect(), 4)
    font = pygame.font.SysFont(None, 24)
    text = font.render(label, True, (255, 255, 255))
    surf.blit(text, text.get_rect(center=surf.get_rect().center))
    return surf


def get_scaled_image(key, image, size):
    cache_key = (key, size)
    cached = scaled_images.get(cache_key)
    if cached is None:
        cached = pygame.transform.smoothscale(image, size)
        scaled_images[cache_key] = cached
    return cached


def load_obstacle_image(current_path, kind, config):
    path = os.path.join(current_path, config["file"])
    size = config["size"]
    if size is None and os.path.exists(path):
        raw = pygame.image.load(path).convert_alpha()
        images[kind] = raw
        config["size"] = raw.get_size()
    else:
        if size is None:
            size = (160, 320)
            config["size"] = size
        images[kind] = load_image(path, size, config["file"])
