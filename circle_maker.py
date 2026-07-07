import pygame

circle_cache = {}

def get_circle(radius,color=(255,255,255,255)):
    global circle_cache
    key=(int(radius),color)
    if key not in circle_cache:
        surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        pygame.draw.circle(
            surf,
            color,
            (radius,radius),
            radius
        )
        circle_cache[key] = surf

    return circle_cache[key]
