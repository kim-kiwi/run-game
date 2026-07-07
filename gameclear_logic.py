
import pygame
import ev
import os

game_state = None

current_path=os.path.dirname(__file__)
image_path=os.path.join(current_path,"assets","images")
sound_path=os.path.join(current_path,"assets","sounds")
ui_imgs={}
ui_imgs["ui_gameclear"]=pygame.image.load(os.path.join(image_path,"ui_gameclear.png")).convert_alpha()

ui_music_started=False
def _play_ui_music():
    global ui_music_started
    if ui_music_started:
        return

    music_path = os.path.join(os.path.dirname(__file__), "assets", "sounds", "gameclear_music.mp3")
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.play(-1)
    ui_music_started = True

def init(gs):
    global game_state, ui_music_started
    game_state=gs
    ui_music_started=False
def do(screen):
    _play_ui_music()
    screen.blit(game_state.font.render(str(game_state.score)+"점", True, (0,0,0)),(50,50))
    screen.blit(ui_imgs["ui_gameclear"], ui_imgs["ui_gameclear"].get_rect(center=(game_state.width*0.5,game_state.height*0.5)))
    for event in ev.poll(ev.MOUSE_CLICK):
        ev.emit(ev.RESET, {"state": -1})
    return True
