import pygame

import camera_logic
from utils import Vector

gameState = None
circles=[]

class Circle:
    def __init__(self,x,y):
        self.pos=Vector(x,y)
        self.scale=0.5
        self.alpha=255
        # self.img=pygame.transform.rotate(imgs["left_punch"],-math.degrees(math.atan2(target_pos.y-self.pos.y,target_pos.x-self.pos.x))+180)
        # self.collided=False
        # self.width=self.img.get_width()
    def update(self):
        self.pos.x+=50
        self.scale+=1
        self.alpha-=50
        if self.alpha<0:
            return False
        return True
    def draw(self, screen):
        rect = pygame.Rect(0,0,50*self.scale,100*self.scale)
        surf = pygame.Surface((50*self.scale+20,100*self.scale), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (200,200,200,self.alpha), rect, width=5); rect.left+=5
        pygame.draw.ellipse(surf, (200,200,200,self.alpha), rect, width=5); rect.left+=5
        pygame.draw.ellipse(surf, (200,200,200,self.alpha), rect, width=5); rect.left+=5
        pygame.draw.ellipse(surf, (200,200,200,self.alpha), rect, width=5); rect.left+=5
        pygame.draw.ellipse(surf, (200,200,200,self.alpha), rect, width=5); rect.left+=5
        screen.blit(surf, surf.get_rect(center=camera_logic.world_point(*self.pos)))

def init(gs):
    global gameState, circles
    gameState=gs
    circles=[]

def do_spawn(pos=Vector(500,500)):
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
