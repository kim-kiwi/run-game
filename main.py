import pygame

pygame.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(32)

import sys
import os

width,height=1300,1000

screen = pygame.display.set_mode((width,height))
pygame.display.set_caption("Hello from Python!")
current_path=os.path.dirname(__file__)

# logics
import gameclear_logic
import background_logic
import camera_logic
import ground_logic
import boss_logic
import boss_bar_logic
import player_logic
import ui_logic
import stage_manager_logic
import state_change_logic
import die_player_logic as die_player
import map_select_logic as map_select
import start_screen_logic
import pause_logic
import hp_logic
from utils import GameState, draw_rect
import ev

gameState=GameState(
    screen=screen,
    state=start_screen_logic.START_STATE,
    speed=15,
    font=pygame.font.Font(os.path.join(current_path,"malgun.ttf"), 48),
    width=width,
    height=height,
    plr=None
)
def reset():
    gameState.reset()
    ev.reset()
    camera_logic.init(gameState)
    background_logic.init(gameState)
    player_logic.init(gameState)
    stage_manager_logic.init(gameState)
    state_change_logic.init(gameState)
    boss_bar_logic.init(gameState)
    ui_logic.init(gameState)
    map_select.init(gameState)
    die_player.init(gameState)
    start_screen_logic.init(gameState)
    pause_logic.init(gameState)
    hp_logic.init(gameState)
    gameclear_logic.init(gameState)
reset()

clock = pygame.time.Clock()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.MOUSEBUTTONDOWN:
            ev.emit(ev.MOUSE_CLICK, {"pos": pygame.mouse.get_pos()})
        if event.type == pygame.QUIT:
            running = False

    for event in ev.poll(ev.RESET):
        reset()
        next_state = event.get("state")
        if isinstance(next_state, int):
            ev.emit(ev.STATE_CHANGE, {"state": next_state})

    state_change_logic.do()
    screen.fill((255,255,255))

    gameState.playtime+=1/60
    pygame.display.set_caption(f"{clock.get_fps():.1f}")
    if gameState.state == 1:
        if pause_logic.is_paused():
            pause_logic.draw_paused(screen)
        else:
            background_logic.do(screen)
            stage_manager_logic.do(screen)
            ground_logic.do(screen, gameState)
            player_logic.do(screen)
            boss_bar_logic.do(screen)
            hp_logic.do(screen)
            pause_logic.do(screen)
            camera_logic.do()
    elif gameState.state == 2:
        die_player.do(screen)
    elif gameState.state == 3:
        map_select.do(screen, gameState)
    elif gameState.state == start_screen_logic.START_STATE:
        start_screen_logic.do(screen, gameState)
    elif gameState.state == 7:
        gameclear_logic.do(screen)
    else:
        ui_logic.do(screen,gameState)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
