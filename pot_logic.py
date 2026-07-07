import os
import random

import pygame

import camera_logic
import ev
import obstacle_common_logic as common
from player_logic import GROUND
from utils import Vector


gameState = None
pots = []
pot_img = None
broken_pot_img = None
tick = 0
next_spawn_tick = 0

POT_WIDTH = 120
POT_HEIGHT = 150
BROKEN_WIDTH = 170
BROKEN_HEIGHT = 85
GRAVITY = 2.0
MOVE_SPEED_BONUS = 1
SPAWN_WAIT_RANGE = (1300, 2100)
MIN_SPACE = 360


class PotObstacle:
    def __init__(self, x):
        self.pos = Vector(x, 0)
        self.vel = Vector(0, 0)
        self.landed = False

    def update(self):
        self.pos.x -= gameState.speed
        if not self.landed:
            self.pos.y += self.vel.y
            self.vel.y += GRAVITY
            floor_y = GROUND
            if self.pos.y >= floor_y:
                self.pos.y = floor_y
                self.vel.y = 0
                self.landed = True

        if self.pos.x < -max(POT_WIDTH, BROKEN_WIDTH):
            return False

        if gameState.plr and gameState.plr.check_collide(
            self.pos.x, self.hit_y(), self.hit_w(), self.hit_h()
        ):
            ev.emit(ev.PLR_DMG)
        return True

    def hit_w(self):
        return BROKEN_WIDTH if self.landed else POT_WIDTH

    def hit_h(self):
        return BROKEN_HEIGHT if self.landed else POT_HEIGHT

    def hit_y(self):
        return self.pos.y - self.hit_h() * 0.5

    def image(self):
        return broken_pot_img if self.landed else pot_img

    def draw(self, screen):
        img = self.image()
        if not img:
            return
        camera_logic.blit_midbottom(screen, img, self.pos.x, self.pos.y)


def init(gs):
    global gameState, pots, pot_img, broken_pot_img, tick, next_spawn_tick
    gameState = gs
    pots = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)

    image_path = os.path.join(os.path.dirname(__file__), "assets", "images")
    pot_img = pygame.image.load(os.path.join(image_path, "pot.png")).convert_alpha()
    pot_img = pygame.transform.smoothscale(pot_img, (POT_WIDTH, POT_HEIGHT))
    broken_pot_img = pygame.image.load(os.path.join(image_path, "broken_pot.png")).convert_alpha()
    broken_pot_img = pygame.transform.smoothscale(
        broken_pot_img, (BROKEN_WIDTH, BROKEN_HEIGHT)
    )
    


def do_spawn():
    if not gameState:
        return False
    pots.append(PotObstacle(gameState.width + POT_WIDTH))
    return True


def do(screen):
    if not gameState:
        return
    del_pots = []
    for i, pot in enumerate(pots):
        alive = pot.update()
        if not alive:
            del_pots.append(i)
        pot.draw(screen)
    for i in reversed(del_pots):
        pots.pop(i)
