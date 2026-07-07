import os
import random

import pygame

import ev
import camera_logic
import obstacle_common_logic as common
from player_logic import GROUND
from utils import Vector


gameState = None
basketballs = []
basketball_img = None
tick = 0
next_spawn_tick = 0

BALL_SIZE = 90
GRAVITY = 1.4
BOUNCE_VELOCITY = -35
MOVE_SPEED_BONUS = 5
SPAWN_WAIT_RANGE = (1200, 1900)

current_path=os.path.dirname(__file__)
sound_path=os.path.join(current_path,"assets","sounds")
꽝 = pygame.mixer.Sound(os.path.join(sound_path, "eraser_drop.wav"))
슈욱 = pygame.mixer.Sound(os.path.join(sound_path, "슈욱.wav"))

class BasketballObstacle:
    def __init__(self, x):
        슈욱.play()
        self.pos = Vector(x, GROUND - BALL_SIZE * 0.5)
        self.vel = Vector(-(gameState.speed + MOVE_SPEED_BONUS), BOUNCE_VELOCITY)
        self.angle = random.randint(0, 359)

    def update(self):
        self.vel.x = -(gameState.speed + MOVE_SPEED_BONUS)
        self.pos += self.vel
        self.vel.y += GRAVITY
        self.angle += 14

        floor_y = GROUND - BALL_SIZE * 0.5
        if self.pos.y >= floor_y:
            꽝.play()
            self.pos.y = floor_y
            self.vel.y = BOUNCE_VELOCITY

        if self.pos.x < -BALL_SIZE:
            return False

        if gameState.plr and gameState.plr.check_collide(
            self.pos.x, self.pos.y, BALL_SIZE * 0.9, BALL_SIZE * 0.9
        ):
            ev.emit(ev.PLR_DMG)
        return True

    def draw(self, screen):
        if not basketball_img:
            return
        rotated = pygame.transform.rotate(basketball_img, self.angle)
        camera_logic.blit_center(screen, rotated, self.pos.x, self.pos.y)


def init(gs):
    global gameState, basketballs, basketball_img, tick, next_spawn_tick
    gameState = gs
    basketballs = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)

    img_path = os.path.join(os.path.dirname(__file__), "assets", "images", "basketball.png")
    basketball_img = pygame.image.load(img_path).convert_alpha()
    basketball_img = pygame.transform.smoothscale(basketball_img, (BALL_SIZE, BALL_SIZE))


def spawn_basketball():
    x = gameState.width + BALL_SIZE
    basketballs.append(BasketballObstacle(x))
    return True


def do_spawn():
    spawn_basketball()


def do(screen):
    if not gameState:
        return
    del_balls = []
    for i, ball in enumerate(basketballs):
        alive = ball.update()
        if not alive:
            del_balls.append(i)
        ball.draw(screen)
    for i in reversed(del_balls):
        basketballs.pop(i)
