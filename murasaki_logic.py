import os
import pygame
import camera_logic
import ev
import gdx
import hitbox_logic
from utils import Vector
import warning_area_logic

current_path=os.path.dirname(__file__)
image_path=os.path.join(current_path,"assets","images")
sound_path=os.path.join(current_path,"assets","sounds")

imgs=gdx.load_atlas(os.path.join(image_path, "murasaki.atlas"), "murasaki", (2,2))

gameState=None
murasaki_list = []

current_path = os.path.dirname(__file__)

SEC=60

render_cache={}

def image_blend_color(image, new_color):
    colored_image = pygame.Surface(image.get_size()).convert_alpha()
    colored_image.fill(new_color)

    output_image = image.copy()
    output_image.blit(colored_image, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    return output_image

class Murasaki:
    def __init__(self):
        self.pos = Vector(0,0)
        self.frame=1
    def update(self):
        self.frame+=0.5
        if self.frame == 150:
            camera_logic.shake(50,15,1*SEC)
        if self.frame == 180:
            camera_logic.shake(50,30,1*SEC)
        if self.frame == 183:
            def dmg():
                ev.emit(ev.PLR_DMG,{"dmg":150})
            # warning_area_logic.do_spawn(pos=Vector(250,450),size=Vector(300,300))
            hitbox_logic.do_spawn(pos=Vector(250,450),size=Vector(300,300),trigger=dmg,time=2)
        if self.frame >= len(imgs):
            return False
        return True
    def draw(self, screen):
        screen.blit(imgs[int(self.frame)], imgs[int(self.frame)].get_rect(topleft=camera_logic.world_point(*self.pos)))

def init(gs):
    global gameState, murasaki_list
    gameState=gs
    murasaki_list=[]
def do_spawn():
    murasaki_list.append(Murasaki())
def do(screen):
    del_murasaki_list=[]
    for i,murasaki in enumerate(murasaki_list):
        alive = murasaki.update()
        if not alive:
            del_murasaki_list.append(i)
        murasaki.draw(screen)
    for i in reversed(del_murasaki_list):
        murasaki_list.pop(i)
