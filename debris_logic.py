import random

from utils import Vector, draw_rect

gameState=None
debris_list = []

SEC=60

class Debris:
    def __init__(self, x, y, color=None, vel=None, size=None, life=None):
        self.pos = Vector(x,y)
        self.vel = vel or Vector(0,-25)
        self.size = size or Vector(25,25)
        self.life=life or 1*SEC
        self.rotdir = random.randint(-45,45)
        self.angle=random.randint(0,360)
        self.color = color or (166, 138, 101)
    def update(self):
        self.pos+=self.vel
        self.angle+=self.rotdir
        self.vel.y+=1
        self.life-=1
        if self.life <= 0:
            return False
        return True
    def draw(self, screen):
        draw_rect(screen, *self.pos, *self.size, self.color, r=self.angle)

def init(gs):
    global gameState, debris_list
    gameState=gs
    debris_list=[]
def do_spawn(pos=Vector(500,700),color=None,size=None,vel=None,life=None):
    debris_list.append(Debris(*pos,color=color,vel=vel,size=size,life=life))
def do(screen):
    debris_del_list=[]
    for i,debris in enumerate(debris_list):
        alive = debris.update()
        if not alive:
            debris_del_list.append(i)
        debris.draw(screen)
    for i in reversed(debris_del_list):
        debris_list.pop(i)
