import pygame

import camera_logic
import circle_maker
from utils import Vector

gameState = None
circles=[]

class Circle:
    def __init__(self,x,y):
        self.pos=Vector(x,y)
        self.radius=0
        self.radius_vel=1
        self.alpha=255
    def update(self):
        if self.radius < gameState.width:
            self.radius=self.radius_vel
            self.radius_vel*=1.1
        self.alpha-=2
        if self.alpha<0:
            return False
        return True
    def draw(self, screen):
        circle=circle_maker.get_circle(self.radius)
        circle.set_alpha(self.alpha)
        screen.blit(circle, circle.get_rect(center=camera_logic.world_point(*self.pos)))

def init(gs):
    global gameState, circles
    gameState=gs
    circles=[]

def do_spawn(pos=Vector(1000,350)):
    circles.append(Circle(*pos))

def do(screen):
    del_circles=[]
    for i,circle in enumerate(circles):
        alive = circle.update()
        if not alive:
            del_circles.append(i)
            continue
        circle.draw(screen)
    for i in reversed(del_circles):
        circles.pop(i)
