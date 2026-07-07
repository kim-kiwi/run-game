import os
import random

import pygame

import ev
import camera_logic
from utils import Vector

import obstacle_common_logic as common


CONFIG = {
    "file": os.path.join("assets", "images", "book.png"),
    "size": (560, 115),
    "hit": (530, 96),
    "bottom": common.GROUND_Y,
}

gameState = None
books = []
book_img = None
tick = 0
next_spawn_tick = 0

SPAWN_WAIT_RANGE = (620, 980)
MIN_SPACE = 760


class BookObstacle:
    def __init__(self, x):
        self.kind = "book"
        self.config = CONFIG
        self.pos = Vector(x, self.config["bottom"])
        self.tick = 0

    def update(self):
        self.tick += 1
        self.pos.x -= common.gameState.speed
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

        obstacle_rect = pygame.Rect(
            self.pos.x - w * 0.5,
            self.pos.y - h,
            w,
            h
        )

        plr_rect = common.player_rect()

        if not plr_rect.colliderect(obstacle_rect):
            return False

        player_falling = common.gameState.plr.vel.y > 0

        return not player_falling

    def platform_rect(self):
        w, h = self.hit_size()
        return pygame.Rect(self.pos.x - w * 0.5, self.pos.y - h, w, 14)

    def draw(self, screen):
        if book_img is None:
            return
        camera_logic.blit_midbottom(screen, book_img, self.pos.x, self.pos.y)


def init(gs):
    global gameState, books, book_img, tick, next_spawn_tick
    gameState = gs
    books = []
    tick = 0
    next_spawn_tick = random.randint(*SPAWN_WAIT_RANGE)
    current_path = os.path.dirname(__file__)
    common.load_obstacle_image(current_path, "book", CONFIG)
    book_img = common.get_scaled_image("book", common.images["book"], CONFIG["size"])


def spawn_book():
    width = CONFIG["size"][0]
    x = gameState.width + width * 0.5
    books.append(BookObstacle(x))
    return True


def do_spawn():
    spawn_book()


def do(screen):
    if not gameState:
        return
    dead = []
    for i, book in enumerate(books):
        if not book.update():
            dead.append(i)
        platform = book.platform_rect()
        if platform:
            gameState.platforms.append(platform)
        book.draw(screen)
    for i in reversed(dead):
        books.pop(i)
