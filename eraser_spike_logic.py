import pygame
import os
import random
from utils import Vector, GameState
import camera_logic
import ev
import test_spike
import book_spike
import obstacle_common_logic as common

gameState=None

books=[]
book_close_img=None
book_open_img=None
eraser_drop_sound=None

BOOK_CLOSE=0
BOOK_OPEN=1
BOOK_ANIM=2

BOOK_WIDTH=240
BOOK_OPEN_WIDTH=180
BOOK_CLOSE_HEIGHT=80
BOOK_OPEN_HEIGHT=260
BOOK_Y=800
ERASER_START_Y=-40
ERASER_FALL_SPEED=34
SPAWN_WAIT_RANGE=(750,1350)
MIN_BOOK_SPACE=520
SPIKE_SAFE_SPACE=260
ANIM_FRAME_TICKS=10

class BookObstacle:
    def __init__(it,x,kind):
        y=BOOK_Y if kind == BOOK_CLOSE else ERASER_START_Y
        it.pos=Vector(x,y)
        it.kind=kind
        it.tick=0
        it.landed=kind == BOOK_CLOSE

    def update(it):
        it.pos.x-=gameState.speed
        it.tick+=1
        if it.kind != BOOK_CLOSE and it.pos.y < BOOK_Y:
            it.pos.y=min(BOOK_Y,it.pos.y+ERASER_FALL_SPEED)
            if it.pos.y == BOOK_Y and not it.landed:
                it.landed=True
                if eraser_drop_sound:
                    eraser_drop_sound.play()

        if it.pos.x < -BOOK_WIDTH:
            return False

        if gameState.plr.check_collide(it.pos.x,it.hit_y(),it.hit_w(),it.hit_h()):
            ev.emit(ev.PLR_DMG)

        return True

    def hit_w(it):
        width=BOOK_WIDTH if it.kind == BOOK_CLOSE else BOOK_OPEN_WIDTH
        return width*0.9

    def hit_h(it):
        return BOOK_CLOSE_HEIGHT if it.kind == BOOK_CLOSE else BOOK_OPEN_HEIGHT

    def hit_y(it):
        return it.pos.y-it.hit_h()*0.5

    def image(it):
        if it.kind == BOOK_CLOSE:
            return book_close_img
        if it.kind == BOOK_OPEN:
            return book_open_img
        return book_close_img if it.tick < ANIM_FRAME_TICKS else book_open_img

    def draw(it,screen):
        img=it.image()
        if not img:
            return
        h=BOOK_CLOSE_HEIGHT if img == book_close_img else BOOK_OPEN_HEIGHT
        w=BOOK_WIDTH if img == book_close_img else BOOK_OPEN_WIDTH
        scaled=pygame.transform.smoothscale(img,(w,h))
        camera_logic.blit_midbottom(screen, scaled, it.pos.x, it.pos.y)

def init(gs: GameState):
    global gameState,books,book_close_img,book_open_img,eraser_drop_sound,tick,next_spawn_tick
    gameState=gs
    books=[]
    tick=0
    next_spawn_tick=random.randint(*SPAWN_WAIT_RANGE)

    current_path=os.path.dirname(__file__)
    image_path=os.path.join(current_path,"assets","images")
    sound_path=os.path.join(current_path,"assets","sounds")
    book_close_img=pygame.image.load(os.path.join(image_path,"book_close.png")).convert_alpha()
    book_open_img=pygame.image.load(os.path.join(image_path,"eraser.png")).convert_alpha()
    eraser_drop_sound=pygame.mixer.Sound(os.path.join(sound_path,"eraser_drop.wav"))
    return

tick=0
next_spawn_tick=0

def spawn_book():
    if getattr(book_spike, "gameState", None):
        return spawn_eraser_on_book_spike()
    if gameState is None:
        return False
    x = gameState.width + BOOK_WIDTH
    books.append(BookObstacle(x, BOOK_OPEN))
    return True


def spawn_eraser_on_book_spike():
    if not getattr(book_spike, "gameState", None):
        return False
    x = book_spike.gameState.width + book_spike.BOOK_WIDTH
    book_spike.books.append(book_spike.BookObstacle(x, book_spike.BOOK_OPEN))
    return True


def do_spawn():
    return spawn_book()

def do(screen):
    if not gameState:
        return
    del_books=[]
    for i,book in enumerate(books):
        alive=book.update()
        if not alive:
            del_books.append(i)
        book.draw(screen)
    for i in reversed(del_books):
        books.pop(i)
    return
