import os
import time

import pygame

import camera_logic
import ev
import map_select_logic as map_select
import ui_logic
from utils import Vector, draw_rect, blit

class Mode:
    NORMAL=1
    SUPERMAN=2

class State:
    STAND=0
    SLIDE=1
    JUMP=2
    ROLL=3

PLR_SIZE_BY_STATE = {}
PLR_SIZE_BY_STATE[State.STAND]=Vector(100,200)
PLR_SIZE_BY_STATE[State.SLIDE]=Vector(200,100)
PLR_SIZE_BY_STATE[State.JUMP]=Vector(100,200)
PLR_SIZE_BY_STATE[State.ROLL]=Vector(125,125)
PLR_OFFSET_BY_STATE = {}
PLR_OFFSET_BY_STATE[State.STAND]=Vector(0,-PLR_SIZE_BY_STATE[State.STAND].y*0.5)
PLR_OFFSET_BY_STATE[State.SLIDE]=Vector(0,-PLR_SIZE_BY_STATE[State.SLIDE].y*0.5)
PLR_OFFSET_BY_STATE[State.JUMP]=Vector(0,-PLR_SIZE_BY_STATE[State.JUMP].y*0.5)
PLR_OFFSET_BY_STATE[State.ROLL]=Vector(0,-PLR_SIZE_BY_STATE[State.ROLL].y*0.5)
GROUND=800
MAX_HP=300
MAX_JMP=2
MAX_BOOST=10
current_path = os.path.dirname(__file__)
IMAGE_DIR = os.path.join(current_path, "assets", "images")
SOUND_DIR = os.path.join(current_path, "assets", "sounds")
run1 = pygame.image.load(os.path.join(IMAGE_DIR, "Run1.png"))
run1 = pygame.transform.scale(run1, (100, 200))
run2 = pygame.image.load(os.path.join(IMAGE_DIR, "Run2.png"))
run2 = pygame.transform.scale(run2, (100, 200))
slide = pygame.image.load(os.path.join(IMAGE_DIR, "Player_sliding.png"))
slide = pygame.transform.scale(slide, (200, 100))
jump = pygame.image.load(os.path.join(IMAGE_DIR, "Player_jump.png"))
jump = pygame.transform.scale(jump, (100, 200))
rolling = pygame.image.load(os.path.join(IMAGE_DIR, "Player_jump2.png"))
rolling = pygame.transform.scale(rolling, (125, 125))
superman1 = pygame.image.load(os.path.join(IMAGE_DIR, "Player_superman1.png"))
superman1 = pygame.transform.scale(superman1, (200, 100))
superman2 = pygame.image.load(os.path.join(IMAGE_DIR, "Player_superman2.png"))
superman2 = pygame.transform.scale(superman2, (200, 100))

gameovered=False
gameover_tick=0
anim_tick=0

class Player:
    def __init__(it):
        it.pos = Vector(300,GROUND)
        it.vel = Vector(0,0)
        it.state = State.STAND
        it.on_ground = False
        it.hp = MAX_HP
        it.jmp = MAX_JMP
        it.jmping = False
        it.boost = MAX_BOOST
        it.angle = 0
        it.offset = Vector(0,0)
        it.no_dmg_time=0
        it.mode = Mode.NORMAL
    def superman_update(it):
        ground_y = GROUND
        it.pos += it.vel
        it.vel *= 0.8
        if it.pos.y >= ground_y:
            it.pos.y=ground_y
            it.vel.y=0
        if it.pos.y < PLR_SIZE_BY_STATE[it.state].y:
            it.pos.y=PLR_SIZE_BY_STATE[it.state].y
            it.vel.y=0
        pressed_keys = pygame.key.get_pressed()
        if pressed_keys[pygame.K_SPACE]:
            it.pos.y-=10
        if pressed_keys[pygame.K_RSHIFT]:
            it.pos.y+=10
    def normal_update(it):
        it.pos += it.vel
        it.vel.y += 3
        ground_y = GROUND
        for platform in getattr(gameState, "platforms", []):
            if (
                platform.left < it.pos.x < platform.right and
                it.vel.y >= 0 and
                it.pos.y <= platform.top + 35
            ):
                ground_y = min(ground_y, platform.top)

        if it.pos.y >= ground_y:
            it.on_ground=True
            it.jmp = MAX_JMP
            it.pos.y=ground_y
            it.vel.y=0
        else:
            it.on_ground=False
        pressed_keys = pygame.key.get_pressed()
        just_pressed_keys = pygame.key.get_just_pressed()
        just_released_keys = pygame.key.get_just_released()
        if just_pressed_keys[pygame.K_SPACE] and it.jmp > 0:
            it.jmp-=1
            it.boost=MAX_BOOST
            it.jmping=True
        if just_released_keys[pygame.K_SPACE]:
            it.jmping=False
        if it.jmping and it.boost > 0:
            it.boost-=1
            it.vel.y=-20
        if pressed_keys[pygame.K_RSHIFT]:
            it.state = State.SLIDE
        else:
            it.state = State.STAND
        if not it.on_ground:
            it.state = State.JUMP
        if not it.on_ground and it.jmp == 0:
            it.angle-=20
            it.state = State.ROLL
        else:
            it.angle=0
    def update(it):
        match it.mode:
            case Mode.NORMAL:
                it.normal_update()
            case Mode.SUPERMAN:
                it.state = State.SLIDE
                it.superman_update()
    def set_mode(it,mode):
        it.mode=mode
        it.angle=0
    def check_collide(it,x2,y2,w2,h2):
        size=PLR_SIZE_BY_STATE[it.state]
        offset=PLR_OFFSET_BY_STATE[it.state]
        x1,y1=it.pos+offset
        w1,h1=size

        return (
            x1-w1*0.5 < x2+w2*0.5 and
            x2-w2*0.5 < x1+w1*0.5 and
            y1-h1*0.5 < y2+h2*0.5 and
            y2-h2*0.5 < y1+h1*0.5
        )
    def draw(it,screen):
        size=PLR_SIZE_BY_STATE[it.state]
        offset=PLR_OFFSET_BY_STATE[it.state]
        alpha = 255 if it.no_dmg_time%10<5 else 100
        image = run1 if anim_tick%10<5 else run2
        if it.state == State.SLIDE:
            image = slide
        if it.state == State.JUMP:
            image = jump
        if it.state == State.ROLL:
            image = rolling
        if it.mode == Mode.SUPERMAN:
            image = superman1 if anim_tick%6<3 else superman2
        image.set_alpha(alpha)
        blit(screen, image, it.pos.x-offset.x, it.pos.y+offset.y, it.angle)

gameState=None
kwang=None
께임오붤=None
hit_tick=0
def init(gs):
    global gameState, kwang, 께임오붤, gameovered, gameover_tick, hit_tick
    kwang = ui_logic.register_sfx_sound(pygame.mixer.Sound(os.path.join(SOUND_DIR, "쾅!.ogg")))
    께임오붤 = ui_logic.register_sfx_sound(pygame.mixer.Sound(os.path.join(SOUND_DIR, "gameover.ogg")))
    gameState=gs
    gameState.initial_plr = Player()
    gameState.plr = gameState.initial_plr
    gameovered=False
    gameover_tick=0
    hit_tick=0
    return

def do(screen):
    global gameover_tick, gameovered, anim_tick, hit_tick
    if not gameState:
        return
    if gameovered:
        if gameover_tick>10:
            gameState.last_score = gameState.score
            gameState.best_score = max(gameState.best_score, gameState.score)
            께임오붤.play()
            ev.emit(ev.STATE_CHANGE, {"state": 2})
            return
        gameover_tick+=1
        return
    for event in ev.poll(ev.PLR_MODE_CHANGE):
        mode = event.get("mode")
        if mode is not None:
            gameState.plr.set_mode(mode)

    heal_events = ev.peek(ev.PLR_HEAL)
    if heal_events:
        for event in heal_events:
            heal_amount = event.get("heal", 0)
            if heal_amount > 0:
                gameState.plr.hp = min(MAX_HP, gameState.plr.hp + heal_amount)
        ev.poll(ev.PLR_HEAL)

    for event in ev.poll(ev.PLR_DMG):
        if gameState.plr.no_dmg_time > 0:
            continue
        kwang.play()
        gameState.plr.hp-=event.get("dmg",30)
        gameState.plr.no_dmg_time=event.get("no_dmg_time",60)
        hit_tick=60
    if gameState.plr.no_dmg_time > 0:
        gameState.plr.no_dmg_time-=1
    if hit_tick > 0:
        hit_tick-=1
    if gameState.plr.hp < 1:
        gameovered=True
        return
    anim_tick+=1
    gameState.plr.update()
    gameState.plr.draw(screen)
    if gameState.selected_map == map_select.MAP_MAIN:
        gameState.plr.hp-=0.01
    score_text = f"SCORE {int(gameState.score):,}"
    score_shadow = gameState.font.render(score_text, True, (0, 0, 0))
    score_surf = gameState.font.render(score_text, True, (255, 255, 255))
    camera_logic.ui_blit_topleft(screen, score_shadow, 54, 114)
    camera_logic.ui_blit_topleft(screen, score_surf, 50, 110)
    gradient = pygame.Surface((gameState.width,gameState.height), pygame.SRCALPHA)
    max_radius=1000
    for r in range(max_radius, 0, -10):
        # 안쪽으로 갈수록 투명
        alpha = int(255 * (r / max_radius))

        pygame.draw.circle(
            gradient,
            (255, 0, 0, alpha*(hit_tick/60)),
            (gameState.width//2, gameState.height//2),
            r
        )
    camera_logic.ui_blit_topleft(screen, gradient, 0, 0)
    return
