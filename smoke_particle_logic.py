import random
import os

import pygame

from utils import Vector, blit

gameState=None
smoke_particles = []

current_path = os.path.dirname(__file__)
IMAGE_DIR = os.path.join(current_path, "assets", "images")
smoke = pygame.image.load(os.path.join(IMAGE_DIR, "smoke.png"))

SEC=60

render_cache={}

def image_blend_color(image, new_color):
    colored_image = pygame.Surface(image.get_size()).convert_alpha()
    colored_image.fill(new_color)

    output_image = image.copy()
    output_image.blit(colored_image, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    return output_image

class SmokeParticle:
    def __init__(self, x, y, color=None, vel=None, scale=None, life=None):
        self.pos = Vector(x,y)
        self.vel = vel or Vector(0,-25)
        self.scale = scale or 0.5
        self.life=life or 1*SEC
        self.init_life=self.life
        self.rotdir = random.randint(-5, 5)
        self.angle=random.randint(0,360)
        self.color = color or (255,255,255)
    def update(self):
        self.pos+=self.vel
        self.angle+=self.rotdir
        self.vel*=0.9
        self.life-=1
        if self.life <= 0:
            return False
        return True
    def draw(self, screen):
        alpha=int(255*(self.life/self.init_life))
        key = (self.color, self.scale, alpha)
        if key not in render_cache:
            render_cache[key] = image_blend_color(smoke,self.color)
            render_cache[key] = pygame.transform.scale(render_cache[key], (smoke.get_width()*self.scale, smoke.get_height()*self.scale))
            render_cache[key].set_alpha(alpha)
        img = render_cache[key]
        blit(screen, img, *self.pos, r=self.angle, cache_key=())



def init(gs):
    global gameState, smoke_particles
    gameState=gs
    smoke_particles=[]
def do_spawn(pos=Vector(500,700),color=None,scale=None,vel=None,life=None):
    smoke_particles.append(SmokeParticle(*pos,color=color,vel=vel,scale=scale,life=life))
def do(screen):
    del_smoke_particles=[]
    for i,debris in enumerate(smoke_particles):
        alive = debris.update()
        if not alive:
            del_smoke_particles.append(i)
        debris.draw(screen)
    for i in reversed(del_smoke_particles):
        smoke_particles.pop(i)
