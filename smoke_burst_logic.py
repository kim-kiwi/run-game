import os
import pygame
import camera_logic
import gdx
from utils import Vector

current_path=os.path.dirname(__file__)
image_path=os.path.join(current_path,"assets","images")
sound_path=os.path.join(current_path,"assets","sounds")

imgs=gdx.load_atlas(os.path.join(image_path, "smoke_burst.atlas"), "smoke", (0.5,0.5))

gameState=None
smoke_particles = []

current_path = os.path.dirname(__file__)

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
        self.vel = vel or Vector(0,0)
        self.frame=0
    def update(self):
        self.pos+=self.vel
        self.vel*=0.9
        self.frame+=2
        if self.frame >= len(imgs):
            return False
        return True
    def draw(self, screen):
        screen.blit(imgs[self.frame], imgs[self.frame].get_rect(center=camera_logic.world_point(*self.pos)))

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
