import math
import os
import random

import pygame

import ev
import camera_logic
import obstacle_common_logic as common
import warning_logic
from player_logic import GROUND
from utils import Vector


gameState = None
volleyballs = []
volleyball_img = None
tick = 0
next_spawn_tick = 0

BALL_SIZE = 105
INTRO_START = Vector(1500, 1000)
INTRO_END = Vector(1000, 250)
INTRO_TICKS = 50
WAIT_TICKS = 35
WARN_TICKS = 80
FLIGHT_SPEED = 100
GRAVITY = 1.15
BOUNCE_DAMPING = 0.9
SPAWN_WAIT_RANGE = (2300, 3600)

DODGE_JUMP = "JUMP"
DODGE_SLIDE = "SLIDE"

current_path=os.path.dirname(__file__)
sound_path=os.path.join(current_path,"assets","sounds")
슈욱 = pygame.mixer.Sound(os.path.join(sound_path, "슈욱.wav"))
슈웅 = pygame.mixer.Sound(os.path.join(sound_path, "슈-웅.wav"))

def smoothstep(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


class VolleyballObstacle:
    def __init__(self,is_slide):
        self.pos = Vector(INTRO_START.x, INTRO_START.y)
        self.vel = Vector(0, 0)
        self.phase = "intro"
        self.tick = 0
        self.dodge = DODGE_SLIDE if is_slide else DODGE_JUMP
        self.warned = False
        self.bounced = False

    def update(self):
        self.tick += 1
        if self.phase == "intro":
            if self.tick==1:
                슈웅.play()
            t = smoothstep(self.tick / INTRO_TICKS)
            self.pos.x = INTRO_START.x + (INTRO_END.x - INTRO_START.x) * t
            self.pos.y = INTRO_START.y + (INTRO_END.y - INTRO_START.y) * t
            if self.tick >= INTRO_TICKS:
                self.phase = "wait"
                self.tick = 0
            return True

        if self.phase == "wait":
            if not self.warned:
                warning_logic.show(f"{self.dodge}!", WARN_TICKS)
                self.warned = True
            if self.tick >= WAIT_TICKS:
                self.launch()
            return True

        self.pos.x += self.vel.x
        self.pos.y += self.vel.y
        self.vel.y += GRAVITY

        radius = BALL_SIZE * 0.5
        if self.pos.y + radius >= GROUND:
            self.pos.y = GROUND - radius
            self.vel.y = -abs(self.vel.y) * BOUNCE_DAMPING
            self.vel.x = -max(gameState.speed + 5, abs(self.vel.x) * 0.75)
            self.bounced = True

        if self.should_collide() and gameState.plr.check_collide(
            self.pos.x, self.hit_y(), BALL_SIZE, BALL_SIZE*2.5
        ):
            ev.emit(ev.PLR_DMG)

        return self.pos.x > -BALL_SIZE and self.pos.y < gameState.height + BALL_SIZE

    def launch(self):
        슈욱.play()
        self.phase = "flight"
        self.tick = 0
        target_y = GROUND if self.dodge == DODGE_JUMP else GROUND+100
        target = Vector(gameState.plr.pos.x, target_y)
        direction = target - self.pos
        length = max(1, math.hypot(direction.x, direction.y))
        self.vel = Vector(direction.x / length * FLIGHT_SPEED, direction.y / length * FLIGHT_SPEED)

    def hit_y(self):
        return GROUND-BALL_SIZE if self.dodge == DODGE_JUMP else GROUND-BALL_SIZE*3

    def should_collide(self):
        return True
        # if self.phase != "flight" or self.bounced:
        #     return False
        # return 150 < self.pos.x < 450

    def draw(self, screen):
        if not volleyball_img:
            return
        angle = -self.tick * 12
        rotated = pygame.transform.rotate(volleyball_img, angle)
        camera_logic.blit_center(screen, rotated, self.pos.x, self.pos.y)
        # pygame.draw.rect(screen, (0, 0, 0), (self.pos.x-BALL_SIZE*0.5, self.hit_y()-BALL_SIZE*0.5, BALL_SIZE, BALL_SIZE*2.5))


def init(gs):
    global gameState, volleyballs, volleyball_img, tick, next_spawn_tick
    gameState = gs
    volleyballs = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)

    img_path = os.path.join(os.path.dirname(__file__), "assets", "images", "volleyball.png")
    volleyball_img = pygame.image.load(img_path).convert_alpha()
    volleyball_img = pygame.transform.smoothscale(volleyball_img, (BALL_SIZE, BALL_SIZE))





class Spawner:
    def __init__(self,slide):
        self.slide=slide
    def do_spawn(self):
        volleyballs.append(VolleyballObstacle(self.slide))

def spawner(slide):
    return Spawner(slide)
def do_spawn():
    volleyballs.append(VolleyballObstacle(False))

def do(screen):
    if not gameState:
        return
    del_balls = []
    for i, ball in enumerate(volleyballs):
        alive = ball.update()
        if not alive:
            del_balls.append(i)
        ball.draw(screen)
    for i in reversed(del_balls):
        volleyballs.pop(i)
