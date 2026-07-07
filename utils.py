import pygame
import math

import camera_logic

class Vector:
    def __init__(it,x,y):
        it.x=x
        it.y=y
    def mag(self):
        return math.sqrt(self.x**2 + self.y**2)
    def norm(self):
        return self*(1/self.mag())
    def __iter__(it):
        return iter([it.x,it.y])
    def __add__(it,other):
        if isinstance(other,(tuple,list)) and len(other)==2:
            other=Vector(*other)
        if isinstance(other,Vector):
            return Vector(it.x+other.x,it.y+other.y)
        elif isinstance(other,(int,float)):
            return Vector(it.x+other,it.y+other)
    def __sub__(it, other):
        if isinstance(other,(tuple,list)) and len(other)==2:
            other=Vector(*other)
        if isinstance(other,Vector):
            return Vector(it.x-other.x,it.y-other.y)
        elif isinstance(other,(int,float)):
            return Vector(it.x-other,it.y-other)
    def __mul__(it, other):
        if isinstance(other,(int,float)):
            return Vector(it.x*other,it.y*other)
    def __neg__(it):
        # x와 y의 부호를 반전한 새로운 객체를 반환
        return Vector(-it.x, -it.y)
    def copy(it):
        return Vector(it.x,it.y)
def draw_rect(screen,x,y,w,h,c,r=0,width=0):
    rect_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(rect_surf, c, (0, 0, w, h), width=width)
    rotated_rect_surf = pygame.transform.rotate(rect_surf, r)
    return camera_logic.blit_center(screen, rotated_rect_surf, x, y)

_blit_cache={}
def blit(screen, surf, x, y, r=0, cache_key=None):
    if cache_key is None:
        return camera_logic.blit_center(screen, surf, x, y, r)
    if cache_key not in _blit_cache:
        _blit_cache[id(surf)] = _blit_cache.get(id(surf), {})
        _blit_cache[id(surf)][cache_key] = camera_logic.blit_center(screen, surf, x, y, r, cache_key=cache_key)
        return _blit_cache[id(surf)][cache_key]
    else:
        camera_logic.blit_center(screen, _blit_cache[id(surf)][cache_key], x, y, r, cache_key=cache_key)
        return _blit_cache[id(surf)][cache_key]

class GameState:
    def __init__(it,state,speed,font,width,height,plr,screen):
        it.initial_state=state
        it.initial_screen=screen
        it.initial_speed=speed
        it.initial_font=font
        it.initial_width=width
        it.initial_height=height
        it.initial_plr=plr
        it.best_score=0
        it.last_score=0
        it.playtime=0
        it.reset()
    def reset(it):
        it.state=it.initial_state
        it.speed=it.initial_speed
        it.font=it.initial_font
        it.width=it.initial_width
        it.height=it.initial_height
        it.plr=it.initial_plr
        it.screen=it.initial_screen
        it.score=0
