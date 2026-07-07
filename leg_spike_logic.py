import os
import random

import pygame

import ev
import camera_logic
from utils import Vector

import obstacle_common_logic as common


LEG_TARGET_BOTTOM = 740
LEG_TOP_Y = 420
LEG_DROP_SPEED = 55
LEG_LIFT_SPEED = 16
LEG_HOLD_TICKS = 12
LEG_DROP_SPEED_RANGE = (40, 68)
LEG_LIFT_SPEED_RANGE = (12, 22)
LEG_HOLD_TICKS_RANGE = (6, 22)
LEG_PHASE_OFFSET_RANGE = (0, 34)
LEG_ROTATION_DEGREES = 18
LEG_HIT_WIDTH_RATIO = 0.13
LEG_HIT_HEIGHT_RATIO = 0.22

CONFIG = {
    "file": os.path.join("assets", "images", "leg.png"),
    "size": None,
    "hit": None,
    "bottom": LEG_TARGET_BOTTOM,
}

gameState = None
legs = []
tick = 0
next_spawn_tick = 0

SPAWN_WAIT_RANGE = (620, 980)
MIN_SPACE = 760


def prepare_config_after_image_load():
    if CONFIG["size"] is None:
        return
    if CONFIG["hit"] is None:
        raw_w, raw_h = CONFIG["size"]
        CONFIG["hit"] = (
            max(1, int(raw_w * LEG_HIT_WIDTH_RATIO)),
            max(1, int(raw_h * LEG_HIT_HEIGHT_RATIO)),
        )


def get_leg_image(image, size):
    cache_key = ("leg_rotated", size, LEG_ROTATION_DEGREES)
    cached = common.scaled_images.get(cache_key)
    if cached is None:
        scaled = common.get_scaled_image("leg", image, size)
        rotated = pygame.transform.rotate(scaled, LEG_ROTATION_DEGREES)
        visible_rect = rotated.get_bounding_rect(min_alpha=1)
        cached = rotated.subsurface(visible_rect).copy()
        common.scaled_images[cache_key] = cached
    return cached


class LegObstacle:
    def __init__(self, x):
        self.kind = "leg"
        self.config = CONFIG
        self.pos = Vector(x, LEG_TOP_Y)
        self.tick = 0
        self.leg_dir = 1
        self.hold_tick = 0
        self.leg_drop_speed = random.randint(*LEG_DROP_SPEED_RANGE)
        self.leg_lift_speed = random.randint(*LEG_LIFT_SPEED_RANGE)
        self.leg_hold_ticks = random.randint(*LEG_HOLD_TICKS_RANGE)
        for _ in range(random.randint(*LEG_PHASE_OFFSET_RANGE)):
            self.update_leg()

    def update(self):
        self.tick += 1
        self.pos.x -= common.gameState.speed
        self.update_leg()
        if self.pos.x < -self.draw_size()[0] * 0.5:
            return False
        if self.collides():
            ev.emit(ev.PLR_DMG)
        return True

    def update_leg(self):
        if self.hold_tick > 0:
            self.hold_tick -= 1
            return

        if self.leg_dir > 0:
            self.pos.y = min(LEG_TARGET_BOTTOM, self.pos.y + self.leg_drop_speed)
            if self.pos.y >= LEG_TARGET_BOTTOM:
                self.leg_dir = -1
                self.hold_tick = self.leg_hold_ticks
        else:
            self.pos.y = max(LEG_TOP_Y, self.pos.y - self.leg_lift_speed)
            if self.pos.y <= LEG_TOP_Y:
                self.leg_dir = 1
                self.hold_tick = self.leg_hold_ticks

    def draw_size(self):
        return self.config["size"]

    def hit_size(self):
        return self.config["hit"]

    def collides(self):
        if common.is_sliding():
            return False
        w, h = self.hit_size()
        obstacle_rect = common.hit_rect(self.pos.x, self.pos.y - h * 0.5, w, h)
        return common.player_rect().colliderect(obstacle_rect)

    def platform_rect(self):
        return None

    def draw(self, screen):
        img = common.images.get(self.kind)
        if img is None:
            return
        scaled = get_leg_image(img, self.draw_size())
        screen.blit(scaled,scaled.get_rect(midbottom=(*self.pos,)))


def init(gs):
    global gameState, legs, tick, next_spawn_tick
    gameState = gs
    legs = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)
    common.load_obstacle_image(os.path.dirname(__file__), "leg", CONFIG)
    prepare_config_after_image_load()


def spawn_leg():
    width = CONFIG["size"][0]
    x = common.gameState.width + width * 0.5
    legs.append(LegObstacle(x))
    return True


def do_spawn():
    spawn_leg()


def do(screen):
    if not gameState:
        return
    dead = []
    for i, leg in enumerate(legs):
        if not leg.update():
            dead.append(i)
        leg.draw(screen)
    for i in reversed(dead):
        legs.pop(i)
