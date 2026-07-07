import os

import pygame

import background_logic
import boss_logic
import circle_effect_logic
import ev
import murasaki_logic
import punch_logic
import smoke_burst_logic
import book_spike_logic
import debris_logic
import eraser_spike_logic as eraser_spike
import hitbox_logic
import hp_dot_logic
import leg_spike_logic
import pan_logic
import player_logic
import score_logic
import score_dot_logic
import smoke_particle_logic
import sword_dot_logic
import test_spike
import book_spike
import basketball_logic
import volleyball_logic
import warning_area_logic
import warning_logic
import kimchi_logic
import pot_logic
import trash_spike_logic
import map_select_logic as map_select
import weakness_impact_logic
import domain_expansion_effect_logic
import obstacle_common_logic as common

gameState=None
tick=0
current=1
SEC=60

stages = [
    30*SEC,
    33*SEC,
    73*SEC
]

def init(gs):
    global gameState, tick
    gameState=gs
    tick=0
    common.init(gameState)
    test_spike.init(gameState)
    book_spike.init(gameState)
    basketball_logic.init(gameState)
    volleyball_logic.init(gameState)
    warning_logic.init(gameState)
    kimchi_logic.init(gameState)
    pot_logic.init(gameState)
    trash_spike_logic.init(gameState)
    pan_logic.init(gameState)
    score_logic.init(gameState)
    score_dot_logic.init(gameState)
    book_spike_logic.init(gameState)
    leg_spike_logic.init(gameState)
    hp_dot_logic.init(gameState)
    boss_logic.init(gameState)
    sword_dot_logic.init(gameState)
    debris_logic.init(gameState)
    smoke_particle_logic.init(gameState)
    hitbox_logic.init(gameState)
    smoke_burst_logic.init(gameState)
    murasaki_logic.init(gameState)
    punch_logic.init(gameState)
    circle_effect_logic.init(gameState)
    warning_area_logic.init(gameState)
    weakness_impact_logic.init(gameState)
    domain_expansion_effect_logic.init(gameState)
    return

current_path = os.path.dirname(__file__)
SOUND_DIR = os.path.join(current_path, "assets", "sounds")
class change_music:
    def __init__(self, new_music):
        self.music=new_music
    def do_spawn(self):
        pygame.mixer.music.fadeout(1)
        pygame.mixer.music.load(os.path.join(SOUND_DIR, f"{self.music}.mp3"))
        pygame.mixer.music.play(-1)


class change_background:
    def __init__(self, new_background, force=False):
        self.background = new_background
        self.is_force = force

    def do_spawn(self):
        background_logic.change_background(self.background, force=self.is_force)


class change_mode:
    def __init__(self, new_mode):
        self.mode=new_mode
    def do_spawn(self):
        ev.emit(ev.PLR_MODE_CHANGE, {"mode": self.mode})
class clear_game:
    def __init__(self):
        pass
    def do_spawn(self):
        ev.emit(ev.STATE_CHANGE, {"state": 7})

s_main=[
    [change_background("background1",True),0],
    [change_mode(player_logic.Mode.NORMAL),0],
    [change_music("1"),0],
    [book_spike,0.8*SEC],[test_spike, 1.6*SEC],
    [test_spike,1.9*SEC],[test_spike,2.1*SEC],[test_spike,2.4*SEC],
    [test_spike,2.7*SEC],
    [test_spike,3.1*SEC],[eraser_spike,3.9*SEC],[book_spike,4.5*SEC],
    [eraser_spike,5.4*SEC],[test_spike,6.8*SEC],
    [book_spike,7.2*SEC],[book_spike,7.8*SEC],[test_spike,8.9*SEC],
    [eraser_spike,9.8*SEC],[test_spike,10.4*SEC],[book_spike,11.2*SEC],
    [book_spike,11.8*SEC],[book_spike,12.5*SEC],
    [test_spike,13.7*SEC],[test_spike,13.8*SEC],[eraser_spike,14.6*SEC],
    [test_spike,15.9*SEC],[test_spike, 16*SEC],[test_spike, 16.1*SEC],[test_spike,16.4*SEC],
    [book_spike,17.8*SEC],[eraser_spike,19*SEC],[test_spike,19.7*SEC],
    [test_spike,20.1*SEC],[book_spike,21.3*SEC],
    [test_spike,22*SEC],[eraser_spike,22.8*SEC],
    [book_spike,23.8*SEC],[test_spike,24.7*SEC],[test_spike,24.8*SEC],[test_spike,24.9*SEC],[test_spike,25.0*SEC],
    [test_spike,25.2*SEC],[book_spike,26.1*SEC],[eraser_spike,26.9*SEC],
    [book_spike,27.9*SEC],[test_spike,28.6*SEC],
    [eraser_spike,29.8*SEC],[test_spike,30.8*SEC],
    [book_spike,31.7*SEC],[test_spike,32.8*SEC],
    [eraser_spike,33.6*SEC],[book_spike,35*SEC],
    [test_spike,35.7*SEC],[test_spike,36.2*SEC],[test_spike,36.8*SEC],
    [eraser_spike,37.4*SEC],[book_spike,39*SEC], [test_spike, 39.8*SEC],
    [test_spike,39.9*SEC],[eraser_spike,40.8*SEC],
    [book_spike,41.6*SEC],[test_spike,42.6*SEC],
    [test_spike,43.8*SEC],[eraser_spike,44.4*SEC],
    [book_spike,45.9*SEC],[test_spike,46.5*SEC],
    [eraser_spike,47.4*SEC],[book_spike,48.3*SEC],
    [test_spike,49.1*SEC],[test_spike, 49.2*SEC],[test_spike,49.3*SEC],[test_spike,49.4*SEC],
    [test_spike, 49.5*SEC],[test_spike, 49.6*SEC],[test_spike, 49.7*SEC],[test_spike, 49.8*SEC],
    [test_spike, 49.9*SEC],[test_spike, 50.0*SEC], [hp_dot_logic,51.5*SEC],
    [change_background("background2"),52*SEC],
    [change_music("2"), 52*SEC],
    [book_spike_logic,53.0*SEC],
    [pot_logic,54.2*SEC],
    [trash_spike_logic,55.6*SEC],
    [trash_spike_logic,56.2*SEC],
    [book_spike_logic,56.9*SEC],
    [leg_spike_logic,58.6*SEC],
    [pot_logic,59.8*SEC],
    [pot_logic,60.6*SEC],
    [pot_logic,61.1*SEC],
    [trash_spike_logic,62.0*SEC],
    [book_spike_logic,62.3*SEC],
    [trash_spike_logic,63.7*SEC],
    [pot_logic,64.3*SEC],
    [pot_logic,64.9*SEC],
    [trash_spike_logic,65.6*SEC],
    [leg_spike_logic,66.2*SEC],
    [leg_spike_logic,66.9*SEC],
    [book_spike_logic,67.9*SEC],
    [trash_spike_logic,69.2*SEC],
    [pot_logic,69.8*SEC],
    [pot_logic,70.4*SEC],
    [book_spike_logic,71.6*SEC],
    [trash_spike_logic,73.0*SEC],
    [trash_spike_logic,74.2*SEC],
    [leg_spike_logic,74.3*SEC],
    [leg_spike_logic,75.0*SEC],
    [leg_spike_logic,75.9*SEC],
    [book_spike_logic,77.2*SEC],
    [pot_logic,78.4*SEC],
    [book_spike_logic,79.1*SEC],
    [book_spike_logic,79.6*SEC],
    [trash_spike_logic,80.9*SEC],
    [pot_logic,82.1*SEC],
    [trash_spike_logic,83.3*SEC],
    [leg_spike_logic,83.8*SEC],
    [book_spike_logic,85.1*SEC],
    [pot_logic,86.3*SEC],
    [book_spike_logic,87.5*SEC],
    [book_spike_logic,88.7*SEC],
    [trash_spike_logic,90.0*SEC],
    [leg_spike_logic,91.7*SEC],
    [pot_logic,92.9*SEC],
    [trash_spike_logic,94.3*SEC],
    [book_spike_logic,95.5*SEC],
    [pot_logic,96.7*SEC],
    [pot_logic,96.8*SEC],
    [pot_logic,97.3*SEC],
    [book_spike_logic,97.9*SEC],
    [leg_spike_logic,99.6*SEC],
    [trash_spike_logic,101.0*SEC],
    [book_spike_logic,102.2*SEC],
    [pot_logic,103.3*SEC],
    [pot_logic,103.4*SEC],
    [trash_spike_logic,104.6*SEC],
    [trash_spike_logic,104.7*SEC],
    [trash_spike_logic,104.8*SEC],
    [book_spike_logic,105.8*SEC],
    [leg_spike_logic,107.5*SEC],
    [pot_logic,108.7*SEC],
    [leg_spike_logic,109.1*SEC],
    [leg_spike_logic,109.2*SEC],
    [leg_spike_logic,109.3*SEC],
    [leg_spike_logic,109.4*SEC],
    [leg_spike_logic,109.5*SEC],
    [leg_spike_logic,109.6*SEC],
    [leg_spike_logic,109.7*SEC],
    [leg_spike_logic,109.8*SEC],
    [leg_spike_logic,109.9*SEC],
    [leg_spike_logic,110.0*SEC],
    [leg_spike_logic,110.1*SEC],
    [leg_spike_logic,110.2*SEC],
    [leg_spike_logic,110.3*SEC],
    [leg_spike_logic,110.4*SEC],
    [leg_spike_logic,110.5*SEC],
    [leg_spike_logic,110.6*SEC],
    [leg_spike_logic,110.7*SEC],
    [leg_spike_logic,110.8*SEC],
    [leg_spike_logic,110.9*SEC],
    [leg_spike_logic,111.0*SEC],
    [leg_spike_logic,111.1*SEC],
    [leg_spike_logic,111.2*SEC],
    [leg_spike_logic,111.3*SEC],
    [leg_spike_logic,111.4*SEC],
    [leg_spike_logic,111.5*SEC],
    [leg_spike_logic,111.6*SEC],
    [leg_spike_logic,111.7*SEC],
    [leg_spike_logic,111.8*SEC],
    [leg_spike_logic,111.9*SEC],
    [leg_spike_logic,112.0*SEC],
    [hp_dot_logic, 114.0*SEC], [hp_dot_logic, 115.0*SEC], [hp_dot_logic, 116.0*SEC], [change_background("background3"),116.0*SEC], [change_music("3"), 116.0*SEC],
    [change_mode(player_logic.Mode.SUPERMAN),125*SEC],
    [boss_logic,125*SEC],
]

s_2=[
    [change_background("background3",True),0],
    [change_mode(player_logic.Mode.SUPERMAN),0],
    [change_music("3"), 0*SEC],
    [boss_logic, 0*SEC],
]
s_3=[]

def spawn_scheduled(module):
    module.do_spawn()

def stage_main(current):
    for o in s_main:
        if int(o[1]) == current:
            spawn_scheduled(o[0])

def stage_1(current):
    for o in s_2:
        if int(o[1]) == current:
            spawn_scheduled(o[0])
def stage_2(current):
    for o in s_3:
        if int(o[1]) == current:
            spawn_scheduled(o[0])

def do(screen):
    global tick, current
    if not gameState:
        return
    current=0
    gameState.platforms = []
    for i, s in enumerate(stages):
        if tick < s:
            current=i+1
            break
    match gameState.selected_map:
        case map_select.MAP_MAIN:
            stage_main(tick)
        case map_select.MAP_GLOW_EASY:
            stage_1(tick)
            pass
        case map_select.MAP_GLOW_HARD:
            stage_2(tick)
            pass
    score_logic.do()
    score_dot_logic.do_spawn()

    domain_expansion_effect_logic.do(screen)
    test_spike.do(screen)
    book_spike.do(screen)
    basketball_logic.do(screen)
    volleyball_logic.do(screen)
    kimchi_logic.do(screen)
    pot_logic.do(screen)
    pan_logic.do(screen)
    warning_logic.do(screen)
    trash_spike_logic.do(screen)
    book_spike_logic.do(screen)
    leg_spike_logic.do(screen)
    debris_logic.do(screen)
    smoke_particle_logic.do(screen)
    boss_logic.do(screen)
    hp_dot_logic.do(screen)
    weakness_impact_logic.do(screen)
    smoke_burst_logic.do(screen)
    murasaki_logic.do(screen)
    punch_logic.do(screen)
    circle_effect_logic.do(screen)
    hitbox_logic.do(screen)
    warning_area_logic.do(screen)

    score_dot_logic.do(screen)
    sword_dot_logic.do(screen)
    tick+=1

    return
