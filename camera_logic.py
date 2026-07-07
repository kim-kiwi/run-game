import pygame
import math


gameState = None
offset_x = 0.0
offset_y = 0.0
camera_zoom = 1.0
ui_offset_x = 0.0
ui_offset_y = 0.0
ui_zoom = 1.0


def init(gs):
    global gameState
    gameState = gs
    reset()

shake_freq=0
shake_amp=0
shake_base_amp=0
shake_tick=0
shake_max_tick=0
def do():
    global shake_tick, shake_max_tick, shake_freq, shake_amp
    if shake_max_tick != 0:
        shake_tick+=1
        shake_amp=shake_base_amp*(1-shake_tick/shake_max_tick)
    if shake_tick>shake_max_tick:
        shake_freq=0
        shake_amp=0
        shake_max_tick=0
        shake_tick=0

def shake(freq,amp,time):
    global shake_power, shake_tick, shake_freq, shake_amp, shake_base_amp, shake_max_tick

    if shake_amp*1.1 < amp:
        shake_freq=freq
        shake_base_amp=amp
        shake_amp=0
        shake_tick=0
        shake_max_tick=time


def reset():
    global offset_x, offset_y, camera_zoom, ui_offset_x, ui_offset_y, ui_zoom
    offset_x = 0.0
    offset_y = 0.0
    camera_zoom = 1.1
    ui_offset_x = 0.0
    ui_offset_y = 0.0
    ui_zoom = 1.0


def set_transform(offset=None, zoom=None, ui_offset=None, ui_zoom_value=None):
    global offset_x, offset_y, camera_zoom, ui_offset_x, ui_offset_y, ui_zoom
    if offset is not None:
        offset_x, offset_y = offset
    if zoom is not None:
        camera_zoom = max(0.01, float(zoom))
    if ui_offset is not None:
        ui_offset_x, ui_offset_y = ui_offset
    if ui_zoom_value is not None:
        ui_zoom = max(0.01, float(ui_zoom_value))


def get_transform():
    return (offset_x, offset_y), camera_zoom


def get_ui_transform():
    return (ui_offset_x, ui_offset_y), ui_zoom

def world_point(x, y):
    (ox, oy), zoom = get_transform()
    if gameState:
        pivot_x = gameState.width * 0.5
        pivot_y = gameState.height * 0.5
    else:
        pivot_x = 0.0
        pivot_y = 0.0
    if shake_max_tick == 0 or shake_max_tick < shake_tick:
        return (
            int(round((pivot_x + (x - pivot_x) * zoom + ox))),
            int(round((pivot_y + (y - pivot_y) * zoom + oy)))
        )
    else:
        return (
            int(round((pivot_x + (x - pivot_x) * zoom + ox))),
            int(round((pivot_y + (y - pivot_y) * zoom + oy) + (math.sin((shake_tick/shake_max_tick) * shake_freq) * shake_amp)))
        )


def ui_point(x, y):
    (ox, oy), zoom = get_ui_transform()
    return (
        int(round(x * zoom + ox)),
        int(round(y * zoom + oy)),
    )


def world_size(width, height):
    _, zoom = get_transform()
    return (
        max(1, int(round(width * zoom))),
        max(1, int(round(height * zoom))),
    )


def scale_surface(surface):
    _, zoom = get_transform()
    return scale_surface_to(surface, zoom)


def scale_surface_to(surface, zoom):
    if zoom == 1.0:
        return surface
    width = max(1, int(round(surface.get_width() * zoom)))
    height = max(1, int(round(surface.get_height() * zoom)))
    if width == surface.get_width() and height == surface.get_height():
        return surface
    return pygame.transform.smoothscale(surface, (width, height))


def _rotated_surface(surface, angle):
    if angle:
        surface = pygame.transform.rotate(surface, angle)
    return surface


_blit_cache={}
def blit_center(screen, surface, x, y, angle=0, cache_key=None):
    _, zoom = get_transform()
    transformed = surface
    if cache_key is None:
        transformed = _rotated_surface(transformed, angle)
        transformed = scale_surface_to(transformed, zoom)
    else:
        _blit_cache[id(surface)] = _blit_cache.get(id(surface), {})
        key=(*cache_key, angle, zoom)
        if key not in _blit_cache[id(surface)]:
            transformed = _rotated_surface(transformed, angle)
            transformed = scale_surface_to(transformed, zoom)
            _blit_cache[id(surface)][key] = transformed
        else:
            transformed = _blit_cache[id(surface)][key]
    rect = transformed.get_rect(center=world_point(x, y))
    screen.blit(transformed, rect)
    return transformed


def blit_midbottom(screen, surface, x, y, angle=0):
    _, zoom = get_transform()
    transformed = _rotated_surface(surface, angle)
    transformed = scale_surface_to(surface, zoom)
    rect = transformed.get_rect(midbottom=world_point(x, y))
    screen.blit(transformed, rect)
    return transformed


def blit_topleft(screen, surface, x, y, angle=0):
    _, zoom = get_transform()
    transformed = _rotated_surface(surface, angle)
    transformed = scale_surface_to(surface, zoom)
    rect = transformed.get_rect(topleft=world_point(x, y))
    screen.blit(transformed, rect)
    return transformed


def draw_rect(screen, color, rect, width=0, border_radius=0):
    x, y, w, h = rect
    scaled_rect = pygame.Rect(world_point(x, y), world_size(w, h))
    scaled_width = width
    scaled_radius = border_radius
    _, zoom = get_transform()
    if width:
        scaled_width = max(1, int(round(width * zoom)))
    if border_radius:
        scaled_radius = max(0, int(round(border_radius * zoom)))
    pygame.draw.rect(
        screen,
        color,
        scaled_rect,
        width=scaled_width,
        border_radius=scaled_radius,
    )


def ui_blit_center(screen, surface, x, y, angle=0):
    _, zoom = get_ui_transform()
    transformed = _rotated_surface(surface, angle)
    transformed = scale_surface_to(surface, zoom)
    rect = transformed.get_rect(center=ui_point(x, y))
    screen.blit(transformed, rect)


def ui_blit_midbottom(screen, surface, x, y, angle=0):
    _, zoom = get_ui_transform()
    transformed = _rotated_surface(surface, angle)
    transformed = scale_surface_to(surface, zoom)
    rect = transformed.get_rect(midbottom=ui_point(x, y))
    screen.blit(transformed, rect)


def ui_blit_topleft(screen, surface, x, y, angle=0):
    _, zoom = get_ui_transform()
    transformed = _rotated_surface(surface, angle)
    transformed = scale_surface_to(surface, zoom)
    rect = transformed.get_rect(topleft=ui_point(x, y))
    screen.blit(transformed, rect)


def ui_draw_rect(screen, color, rect, width=0, border_radius=0):
    x, y, w, h = rect
    scaled_rect = pygame.Rect(ui_point(x, y), ui_size(w, h))
    scaled_width = width
    scaled_radius = border_radius
    _, zoom = get_ui_transform()
    if width:
        scaled_width = max(1, int(round(width * zoom)))
    if border_radius:
        scaled_radius = max(0, int(round(border_radius * zoom)))
    pygame.draw.rect(
        screen,
        color,
        scaled_rect,
        width=scaled_width,
        border_radius=scaled_radius,
    )


def ui_size(width, height):
    _, zoom = get_ui_transform()
    return (
        max(1, int(round(width * zoom))),
        max(1, int(round(height * zoom))),
    )
