import os

import pygame

import camera_logic
import ev
from utils import Vector

import obstacle_common_logic as common
import random


TRASH_ROLL_SPEED = 28
TRASH_ROLL_DIRECTION = 1
TRASH_ROLL_EXTRA_SPIN = 1.08

CONFIG = {
    "file": os.path.join("assets", "images", "trash.png"),
    "size": (130, 130),
    "hit": (92, 92),
    "bottom": common.GROUND_Y,
}

gameState = None
trashes = []
trash_img = None
tick = 0
next_spawn_tick = 0

SPAWN_WAIT_RANGE = (620, 980)
MIN_SPACE = 760


class TrashObstacle:
    def __init__(self, x):
        self.kind = "trash"
        self.config = CONFIG
        self.pos = Vector(x, self.config["bottom"])
        self.tick = 0
        self.angle = 0

    def update(self):
        self.tick += 1
        self.pos.x -= TRASH_ROLL_SPEED
        radius = max(1, self.draw_size()[0] * 0.5)
        roll_degrees = (TRASH_ROLL_SPEED / radius) * 57.295779513 * TRASH_ROLL_EXTRA_SPIN
        self.angle += roll_degrees * TRASH_ROLL_DIRECTION
        if self.pos.x < -self.draw_size()[0] * 0.5:
            return False
        if self.collides():
            ev.emit(ev.PLR_DMG)
        return True

    def draw_size(self):
        return self.config["size"]

    def hit_size(self):
        return self.config["hit"]

    def collides(self):
        w, h = self.hit_size()
        obstacle_rect = common.hit_rect(self.pos.x, self.pos.y - h * 0.5, w, h)
        return common.player_rect().colliderect(obstacle_rect)

    def platform_rect(self):
        return None

    def draw(self, screen):
        if trash_img is None:
            return
        scaled = trash_img
        scaled = pygame.transform.rotozoom(scaled, self.angle, 1)
        camera_logic.blit_midbottom(screen, scaled, self.pos.x, self.pos.y)


def init(gs):
    global gameState, trashes, trash_img, tick, next_spawn_tick
    gameState = gs
    trashes = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)
    common.load_obstacle_image(os.path.dirname(__file__), "trash", CONFIG)
    trash_img = common.get_scaled_image("trash", common.images["trash"], CONFIG["size"])


def spawn_trash():
    width = CONFIG["size"][0]
    x = gameState.width + width * 0.5
    trashes.append(TrashObstacle(x))
    return True


def do_spawn():
    spawn_trash()


def do(screen):
    if not gameState:
        return
    dead = []
    for i, trash in enumerate(trashes):
        if not trash.update():
            dead.append(i)
        trash.draw(screen)
    for i in reversed(dead):
        trashes.pop(i)
