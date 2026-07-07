import math
import os
import random

import pygame

import camera_logic
import ev
import obstacle_common_logic as common
from utils import Vector


gameState = None
pans = []
pan_img = None

PAN_WIDTH = 120
PAN_HEIGHT = 240
GRAVITY = 1
FALL_SPEED_LIMIT = 26
BOUNCE_DAMPING = 0.72
BOUNCE_MIN_UPWARD = 8
ROTATION_SPEED = 12


class PanObstacle:
    def __init__(self, x, y, vel=None):
        self.pos = Vector(x, y)
        self.angle = 0
        self.acc = vel or Vector(-4,0)
        self.angle_vel = ROTATION_SPEED
        self.render_surface = pan_img
        self.render_bottom = PAN_HEIGHT
        self.vel = self.acc

    def refresh_render_cache(self):
        if not pan_img:
            return
        self.render_surface = pygame.transform.rotozoom(pan_img, self.angle, 1)
        mask = pygame.mask.from_surface(self.render_surface)
        rects = mask.get_bounding_rects()
        if rects:
            self.render_bottom = max(rect.bottom for rect in rects)
        else:
            self.render_bottom = self.render_surface.get_height()

    def world_bottom_y(self):
        half_h = self.render_surface.get_height() * 0.5
        return self.pos.y - half_h + self.render_bottom

    def update(self):
        self.angle = (self.angle + self.angle_vel) % 360
        self.refresh_render_cache()

        self.pos.x += self.vel.x-gameState.speed
        self.vel.y += GRAVITY
        self.pos.y += self.vel.y

        floor_y = common.GROUND_Y
        if self.world_bottom_y() >= floor_y:
            half_h = self.render_surface.get_height() * 0.5
            self.pos.y = floor_y - self.render_bottom + half_h
            self.vel.y = -max(BOUNCE_MIN_UPWARD, abs(self.vel.y) * BOUNCE_DAMPING)

        if self.pos.x < -PAN_WIDTH:
            return False

        if gameState.plr and gameState.plr.check_collide(
            self.pos.x, self.pos.y, PAN_WIDTH, PAN_HEIGHT
        ):
            ev.emit(ev.PLR_DMG)
        return True

    def draw(self, screen):
        if not self.render_surface:
            return
        camera_logic.blit_center(screen, self.render_surface, self.pos.x, self.pos.y)


def init(gs):
    global gameState, pans, pan_img
    gameState = gs
    pans = []

    image_path = os.path.join(os.path.dirname(__file__), "assets", "images", "pan.png")
    pan_img = pygame.image.load(image_path).convert_alpha()
    pan_img = pygame.transform.smoothscale(pan_img, (PAN_WIDTH, PAN_HEIGHT))
    




def degtovec(deg):
    radian = math.radians(deg)
    x = math.cos(radian)
    y = math.sin(radian)
    return Vector(x,y)

def do_spawn():
    if not gameState:
        return False

    pans.append(PanObstacle(800,200,vel=-degtovec(0)*12))
    pans.append(PanObstacle(800,200,vel=-degtovec(15)*15))
    pans.append(PanObstacle(800,200,vel=-degtovec(30)*9))
    pans.append(PanObstacle(800,200,vel=-degtovec(45)*10))
    pans.append(PanObstacle(800,200,vel=-degtovec(60)*12))
    return True


def do(screen):
    if not gameState:
        return
    dead = []
    for i, pan in enumerate(pans):
        if not pan.update():
            dead.append(i)
        pan.draw(screen)
    for i in reversed(dead):
        pans.pop(i)
