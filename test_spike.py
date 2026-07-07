import pygame
import os
import random
import math
import struct
from utils import Vector, GameState
import camera_logic
import ev
import obstacle_common_logic as common

gameState=None

spikes=[]
pencil_img=None
pencil_hit_sound=None

PENCIL_WIDTH=90
PENCIL_TARGET_BOTTOM=690
PENCIL_DROP_SPEED=72
SPAWN_WAIT_RANGE=(900,1600)
COMBO_COUNT_RANGE=(1,5)
COMBO_MIN_SPACE=4
BOOK_SAFE_SPACE=260

class CeilingPencil:
    def __init__(it,x):
        it.pos=Vector(x,0)
        it.bottom=0
        it.hit_played=False
    def update(it):
        it.pos.x-=gameState.speed
        if it.pos.x < -gameState.width:
            return False
        if it.bottom < PENCIL_TARGET_BOTTOM:
            it.bottom=min(PENCIL_TARGET_BOTTOM,it.bottom+PENCIL_DROP_SPEED)
            if it.bottom >= PENCIL_TARGET_BOTTOM and not it.hit_played:
                play_hit_sound()
                it.hit_played=True

        if gameState.plr.check_collide(it.pos.x,it.bottom*0.5,PENCIL_WIDTH,it.bottom):
            ev.emit(ev.PLR_DMG)

        return True
    def draw(it,screen):
        if not pencil_img or it.bottom <= 0:
            return
        scaled=pygame.transform.smoothscale(pencil_img,(PENCIL_WIDTH,int(it.bottom)))
        camera_logic.blit_topleft(screen, scaled, it.pos.x - PENCIL_WIDTH * 0.5, 0)

def make_hit_sound():
    try:
        rate, _, channels=pygame.mixer.get_init()
        duration=0.16
        sample_count=int(rate*duration)
        frames=[]
        for i in range(sample_count):
            t=i/rate
            envelope=max(0,1-t/duration)**2.7
            tone=math.sin(2*math.pi*150*t)*0.55+math.sin(2*math.pi*430*t)*0.22
            noise=(random.random()*2-1)*0.32
            click=0.8 if i < 70 else 0
            sample=int(max(-1,min(1,(tone+noise+click)*envelope*0.8))*32767)
            packed=struct.pack("<h",sample)
            frames.append(packed*channels)
        return pygame.mixer.Sound(buffer=b"".join(frames))
    except pygame.error:
        return None

def play_hit_sound():
    if pencil_hit_sound:
        pencil_hit_sound.play()

def init(gs: GameState):
    global gameState,spikes,pencil_img,pencil_hit_sound,tick,next_spawn_tick,combo_left,next_combo_gap
    spikes=[]
    gameState=gs
    tick=0
    next_spawn_tick=random.randint(*SPAWN_WAIT_RANGE)
    combo_left=0
    next_combo_gap=0
    img_path=os.path.join(os.path.dirname(__file__),"assets","images","pencil.png")
    pencil_img=pygame.image.load(img_path).convert_alpha()
    pencil_hit_sound=make_hit_sound()
    return

tick=0
next_spawn_tick=0
combo_left=0
next_combo_gap=0

def spawn_pencil():
    spikes.append(CeilingPencil(gameState.width + PENCIL_WIDTH))
    return True


def do_spawn():
    spawn_pencil()

def do(screen):
    if not gameState:
        return
    del_spikes=[]
    for i,spike in enumerate(spikes):
        alive=spike.update()
        if not alive:
            del_spikes.append(i)
        spike.draw(screen)
    for i in reversed(del_spikes):
        spikes.pop(i)
    return
