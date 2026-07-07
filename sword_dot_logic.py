import os
import random

import camera_logic
import boss_logic
import ev
import map_select_logic as map_select
import obstacle_common_logic as common
from utils import Vector


gameState = None
sword_dots = []
tick = 0
next_spawn_tick = 0

SEC=60
SWORD_SIZE = (66, 66)
SWORD_HIT_SIZE = (42, 42)
SPAWN_WAIT_RANGE = (1*SEC, 5*SEC)
DOT_SPEED_BONUS = 0
DOT_OBSTACLE_CLEARANCE = 300
DOT_MIN_SPACE = 120
SWORD_DAMAGE = 20


class SwordDot:
    def __init__(self, x, y):
        self.pos = Vector(x, y)
        self.tick = 0

    def update(self):
        self.tick += 1
        self.pos.x -= gameState.speed + DOT_SPEED_BONUS
        if self.pos.x < -SWORD_SIZE[0] * 0.5:
            return False
        if self.collides():
            ev.emit(ev.BOSS_DMG, {"amount": SWORD_DAMAGE})
            return False
        return True

    def collides(self):
        w, h = SWORD_HIT_SIZE
        sword_rect = common.hit_rect(self.pos.x, self.pos.y, w, h)
        return common.player_rect().colliderect(sword_rect)

    def draw(self, screen):
        img = common.images.get("sword_dot")
        if img is None:
            return
        scaled = common.get_scaled_image("sword_dot", img, SWORD_SIZE)
        camera_logic.blit_center(screen, scaled, self.pos.x, self.pos.y)


def init(gs):
    global gameState, sword_dots, tick, next_spawn_tick
    gameState = gs
    sword_dots = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)

    current_path = os.path.dirname(__file__)
    common.images["sword_dot"] = common.load_image(
        os.path.join(current_path, "assets", "images", "sword.png"),
        SWORD_SIZE,
        "sword.png",
    )



def spawn_sword_dot():
    width = SWORD_SIZE[0]
    x = gameState.width + width * 0.5
    y = random.choice([
        common.GROUND_Y - SWORD_SIZE[1] // 2,
        common.GROUND_Y - 210,
        common.GROUND_Y - 360,
        common.GROUND_Y - 510,
    ])
    sword_dots.append(SwordDot(x, y))
    return True


def do_spawn():
    global tick, next_spawn_tick
    if not gameState or not boss_logic.has_boss():
        return
    if tick >= next_spawn_tick:
        if spawn_sword_dot():
            tick = 0
            next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)
        else:
            tick = max(0, next_spawn_tick - 90)
    else:
        tick += 1

def do(screen):
    if not gameState:
        return
    dead = []
    for i, dot in enumerate(sword_dots):
        if not dot.update():
            dead.append(i)
        else:
            dot.draw(screen)
    for i in reversed(dead):
        sword_dots.pop(i)
