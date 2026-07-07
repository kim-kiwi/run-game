import pygame
import os
import math

import camera_logic
import ev
import hitbox_logic
import smoke_burst_logic
from utils import Vector
import warning_area_logic

gameState = None
punches=[]

current_path=os.path.dirname(__file__)
boss_teacher_path=os.path.join(current_path,"assets","boss_teacher")
image_path=os.path.join(current_path,"assets","images")
sound_path=os.path.join(current_path,"assets","sounds")
imgs={}
imgs["left_punch"]=pygame.image.load(os.path.join(boss_teacher_path,"left_punch.png")).convert_alpha()
imgs["left_punch"]=pygame.transform.smoothscale(imgs["left_punch"], (imgs["left_punch"].get_width()*0.5,imgs["left_punch"].get_height()*0.5))
imgs["right_punch"]=pygame.image.load(os.path.join(boss_teacher_path,"right_punch.png")).convert_alpha()
imgs["right_punch"]=pygame.transform.smoothscale(imgs["right_punch"], (imgs["right_punch"].get_width()*0.5,imgs["right_punch"].get_height()*0.5))

class Punch:
    def __init__(self,x,y,target_pos):
        self.pos=Vector(x,y)
        self.vel=(target_pos-self.pos).norm()*200
        self.img=pygame.transform.rotate(imgs["left_punch"],-math.degrees(math.atan2(target_pos.y-self.pos.y,target_pos.x-self.pos.x))+180)
        self.collided=False
        self.width=self.img.get_width()
    def update(self):
        self.pos+=self.vel
        if not self.collided and self.pos.x < 0:
            def dmg():
                ev.emit(ev.PLR_DMG,{"no_dmg_time":0})
            hitbox_logic.do_spawn(pos=Vector(200,self.pos.y+25),size=Vector(200,50),time=2,trigger=dmg)
            # warning_area_logic.do_spawn(pos=Vector(200,self.pos.y+25),size=Vector(200,50),time=0.1*60)
            # smoke_burst_logic.do_spawn(pos=Vector(150,self.pos.y))
            self.collided=True
        if self.pos.x < -self.width:
            return False
        return True
    def draw(self, screen):
        screen.blit(self.img, self.img.get_rect(center=camera_logic.world_point(*self.pos)))

def init(gs):
    global gameState, punches
    gameState=gs
    punches=[]

def do_spawn(pos=Vector(500,500),target=Vector(0,0)):
    punches.append(Punch(*pos,target))

def do(screen):
    del_punches=[]
    for i,punch in enumerate(punches):
        alive = punch.update()
        if not alive:
            del_punches.append(i)
        punch.draw(screen)
    for i in reversed(del_punches):
        punches.pop(i)
