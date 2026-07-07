import os
import random

import camera_logic
import obstacle_common_logic as common
from utils import Vector


gameState = None
score_dots = []
tick = 0
next_spawn_tick = 0
rainbow_dot_spawned = False
score_dot_spawn_count = 0

DOT_SIZE = (58, 58)
DOT_HIT_SIZE = (46, 46)
SPAWN_WAIT_RANGE = (220, 360)
DOT_GROUND_Y = common.GROUND_Y - DOT_SIZE[1] // 2
DOT_JUMP_Y = common.GROUND_Y - 210
DOT_DOUBLE_JUMP_Y = common.GROUND_Y - 360
DOT_SPEED_BONUS = 0
DOT_OBSTACLE_CLEARANCE = 320
DOT_MIN_SPACE = 120

DOT_CONFIG = {
    "dot_red": {
        "file": os.path.join("assets", "images", "dot_red1000.png"),
        "size": DOT_SIZE,
        "hit": DOT_HIT_SIZE,
        "score": 1000,
    },
    "dot_blue": {
        "file": os.path.join("assets", "images", "dot_blue5000.png"),
        "size": DOT_SIZE,
        "hit": DOT_HIT_SIZE,
        "score": 5000,
    },
    "dot_rainbow": {
        "file": os.path.join("assets", "images", "dot_rainbow10000.png"),
        "size": DOT_SIZE,
        "hit": DOT_HIT_SIZE,
        "score": 10000,
    },
}


class ScoreDot:
    def __init__(self, kind, x, y):
        self.kind = kind
        self.config = DOT_CONFIG[kind]
        self.pos = Vector(x, y)
        self.tick = 0

    def update(self):
        self.tick += 1
        self.pos.x -= gameState.speed + DOT_SPEED_BONUS
        if self.pos.x < -self.config["size"][0] * 0.5:
            return False
        if self.collides():
            gameState.score += self.config["score"]
            return False
        return True

    def collides(self):
        w, h = self.config["hit"]
        dot_rect = common.hit_rect(self.pos.x, self.pos.y, w, h)
        return common.player_rect().colliderect(dot_rect)

    def draw(self, screen):
        img = common.images.get(self.kind)
        if img is None:
            return
        scaled = common.get_scaled_image(self.kind, img, self.config["size"])
        camera_logic.blit_center(screen, scaled, self.pos.x, self.pos.y)


def init(gs):
    global gameState, score_dots, tick, next_spawn_tick, rainbow_dot_spawned, score_dot_spawn_count
    gameState = gs
    score_dots = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)
    rainbow_dot_spawned = False
    score_dot_spawn_count = 0

    current_path = os.path.dirname(__file__)
    for kind, config in DOT_CONFIG.items():
        common.images[kind] = common.load_image(
            os.path.join(current_path, config["file"]),
            config["size"],
            config["file"],
        )
def spawn_score_dot():
    global rainbow_dot_spawned, score_dot_spawn_count
    choices = [
        "dot_red", "dot_red", "dot_red", "dot_red", "dot_red",
        "dot_red", "dot_red", "dot_red", "dot_red", "dot_red",
        "dot_red", "dot_red", "dot_red", "dot_red", "dot_red",
        "dot_red", "dot_red", "dot_red", "dot_red", "dot_red",
        "dot_blue", "dot_blue", "dot_blue", "dot_blue", "dot_blue",
        "dot_blue", "dot_blue", "dot_blue", "dot_blue", "dot_blue",
        "dot_rainbow",
    ]
    kind = "dot_rainbow" if not rainbow_dot_spawned else random.choice(choices)
    width = DOT_CONFIG[kind]["size"][0]
    x = gameState.width + width * 0.5
    y = random.choice([
        DOT_GROUND_Y, DOT_GROUND_Y, DOT_GROUND_Y, DOT_GROUND_Y,
        DOT_JUMP_Y, DOT_JUMP_Y,
        DOT_DOUBLE_JUMP_Y,
    ])
    score_dots.append(ScoreDot(kind, x, y))
    score_dot_spawn_count += 1
    if kind == "dot_rainbow":
        rainbow_dot_spawned = True
    return True


def do_spawn():
    global tick, next_spawn_tick
    if not gameState:
        return
    if tick >= next_spawn_tick:
        if spawn_score_dot():
            tick = 0
            next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)
        else:
            tick = max(0, next_spawn_tick - 90)
    else:
        tick += gameState.speed


def do(screen):
    if not gameState:
        return
    dead = []
    for i, dot in enumerate(score_dots):
        if not dot.update():
            dead.append(i)
        else:
            dot.draw(screen)
    for i in reversed(dead):
        score_dots.pop(i)
