import pygame
import os

gameState=None
background_images={}
current_background_name="background1"
current_background_surface=None
background_tiles=[]
background_source_size=None
pending_background_name=None

current_path = os.path.dirname(__file__)
image_path = os.path.join(current_path, "assets", "images")


def _load_background(name):
    img = pygame.image.load(os.path.join(image_path, f"{name}.png")).convert()
    return img


def _build_background_surface(image):
    target_h = gameState.height
    src_w, src_h = image.get_size()
    if src_h <= 0:
        return None

    scaled_w = max(1, int(round(src_w * (target_h / src_h))))
    scaled = pygame.transform.smoothscale(image, (scaled_w, target_h))

    if scaled_w >= gameState.width:
        return scaled

    tiled_width = gameState.width
    tiled = pygame.Surface((tiled_width, target_h)).convert()
    x = 0
    while x < tiled_width:
        tiled.blit(scaled, (x, 0))
        x += scaled_w
    return tiled

def change_background(name,force=False):
    global current_background_name, current_background_surface, background_tiles, background_source_size, pending_background_name
    current_background_name = name
    current_background_surface = _build_background_surface(background_images[name])
    background_source_size = background_images[name].get_size()
    if force:
        background_tiles = [
            [0, current_background_surface],
            [current_background_surface.get_width(), current_background_surface],
        ]

def init(gs):
    global gameState, background_images, current_background_name, current_background_surface, background_tiles, background_source_size, pending_background_name
    gameState=gs
    background_images = {
        "background1": _load_background("background1"),
        "background2": _load_background("background2"),
        "background3": _load_background("background3"),
    }
    current_background_name = "background1"
    current_background_surface = _build_background_surface(background_images[current_background_name])
    background_source_size = background_images[current_background_name].get_size()
    background_tiles = [
        [0, current_background_surface],
        [current_background_surface.get_width(), current_background_surface],
    ]
    return


def do(screen):
    if not gameState:
        return
    if current_background_surface is None:
        return
    for tile in background_tiles:
        tile[0] -= gameState.speed*0.5

    left_tile = min(background_tiles, key=lambda tile: tile[0])
    right_tile = max(background_tiles, key=lambda tile: tile[0])
    if left_tile[0] <= -left_tile[1].get_width():
        left_tile[0] = right_tile[0] + right_tile[1].get_width()
        left_tile[1] = current_background_surface

    for x, surf in sorted(background_tiles, key=lambda tile: tile[0]):
        screen.blit(surf, (x, 0))
    return
