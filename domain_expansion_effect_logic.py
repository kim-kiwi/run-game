import pygame
import camera_logic
import circle_maker
from utils import Vector, draw_rect
import random

gameState=None
entities=[]

def ease_out_back(t):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

SEC=60
class DEParicle:
    def __init__(self,pos,radius):
        self.pos=pos
        self.target_radius=radius
        self.radius=0
        self.alpha=255
        self.t=0
    def update(self):
        self.radius+=(self.target_radius-self.radius)*0.2
        if self.radius>=self.target_radius*0.99:
            self.t+=1
            if self.t>10:
                return False
        return True
    def draw(self, screen):
        # phase=self.time/self.init_time
        # iphase=1-phase
        circle=circle_maker.get_circle(self.radius,(0,0,0,255))
        # circle.set_alpha(self.alpha)
        screen.blit(circle, circle.get_rect(center=camera_logic.world_point(*self.pos)))

class Swiper:
    def __init__(self):
        self.x=gameState.width
        self.t=0
        pass
    def update(self):
        if self.x>0:
            self.x-=20
            for _ in range(2):
                entities.append(DEParicle(Vector(self.x-100,random.randint(0,gameState.height)),100))
                entities.append(DEParicle(Vector(self.x-100,random.randint(0,gameState.height)),100))
        return True
    def draw(self, screen):
        pygame.draw.rect(screen,(0,0,0),(self.x,0,gameState.width,gameState.height))
        pass

def do_spawn(x=0):
    if len(entities)>0:
        return
    entities.append(Swiper())
def init(gs):
    global gameState, entities
    gameState=gs
    entities=[]
def do(screen):
    del_entities=[]
    for i,entity in enumerate(entities):
        alive = entity.update()
        if not alive:
            del_entities.append(i)
        entity.draw(screen)
    for i in reversed(del_entities):
        entities.pop(i)
