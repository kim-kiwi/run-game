import os
import random

import pygame

import ev
import camera_logic
import obstacle_common_logic as common
from player_logic import GROUND
from utils import Vector


gameState = None
kimchis = []
kimchi_img = None

KIMCHI_WIDTH = 200
KIMCHI_HEIGHT = 100
MIN_SPACE = 420


class KimchiObstacle:
    def __init__(self, x):
        self.pos = Vector(x, GROUND)

    def update(self):
        self.pos.x -= gameState.speed
        if self.pos.x < -KIMCHI_WIDTH:
            return False

        if gameState.plr and gameState.plr.check_collide(
            self.pos.x, self.hit_y(), KIMCHI_WIDTH, KIMCHI_HEIGHT
        ):
            ev.emit(ev.PLR_DMG)
        return True

    def hit_y(self):
        return self.pos.y - KIMCHI_HEIGHT * 0.5

    def draw(self, screen):
        if not kimchi_img:
            return
        camera_logic.blit_midbottom(screen, kimchi_img, self.pos.x, self.pos.y)


def init(gs):
    global gameState, kimchis, kimchi_img
    gameState = gs
    kimchis = []

    img_path = os.path.join(os.path.dirname(__file__), "assets", "images", "kimchi.png")
    kimchi_img = pygame.image.load(img_path).convert_alpha()
    kimchi_img = pygame.transform.smoothscale(kimchi_img, (KIMCHI_WIDTH, KIMCHI_HEIGHT))

def spawn_kimchi():
    x = gameState.width + KIMCHI_WIDTH
    kimchis.append(KimchiObstacle(x))
    return True

def do_spawn():
    spawn_kimchi()

def do(screen):
    if not gameState:
        return
    del_kimchis = []
    for i, kimchi in enumerate(kimchis):
        alive = kimchi.update()
        if not alive:
            del_kimchis.append(i)
        kimchi.draw(screen)
    for i in reversed(del_kimchis):
        kimchis.pop(i)
