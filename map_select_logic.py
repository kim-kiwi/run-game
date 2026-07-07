import math
import os
import random

import pygame

import ev


BG_COLOR = (255, 255, 255)
GRID_BASE = (22, 26, 36)
GRID_PULSE = (35, 42, 58)
GLOW_MAIN = (60, 65, 80)
GLOW_EASY = (0, 120, 70)
GLOW_HARD = (150, 10, 45)
CARD_BASE = (32, 34, 42)
CARD_SHADOW = (16, 17, 22)
CARD_LINE_N = (55, 58, 68)
TEXT_MAIN = (0,0,0)
TEXT_MUTED = (120, 125, 135)
ACTIVE_EASY = (46, 204, 113)
ACTIVE_HARD = (255, 46, 99)
MAP_MAIN = "main_building"
MAP_GLOW_EASY = "glow_ez"
MAP_GLOW_HARD = "glow_hard"

map_ui = None

current_path=os.path.dirname(__file__)
image_path=os.path.join(current_path,"assets","images")
sound_path=os.path.join(current_path,"assets","sounds")
ui_imgs={}
ui_imgs["ui_map_select_normal"]=pygame.image.load(os.path.join(image_path,"ui_map_select_normal.png")).convert_alpha()
ui_imgs["ui_map_select_only_boss"]=pygame.image.load(os.path.join(image_path,"ui_map_select_only_boss.png")).convert_alpha()
ui_imgs["ui_map_select_title"]=pygame.image.load(os.path.join(image_path,"ui_map_select_title.png")).convert_alpha()
ui_imgs["ui_back_btn"]=pygame.image.load(os.path.join(image_path,"ui_back_btn.png")).convert_alpha()

class PremiumMapCard3D:
    def __init__(self, cx, cy, w, h, img, map_id=None):
        self.cx = cx
        self.cy = cy
        self.w = w
        self.h = h
        self.img=img
        self.map_id = map_id
        self.hovered = False
        self.anim_ratio = 0.0

    def collision_rect(self):
        return pygame.Rect(self.cx - self.w // 2, self.cy - self.h // 2 - 16, self.w, self.h + 28)

    def update(self, mouse_pos):
        self.hovered = self.collision_rect().collidepoint(mouse_pos)
        target = 1.0 if self.hovered else 0.0
        self.anim_ratio += (target - self.anim_ratio) * 0.15

    def is_clicked(self, pos):
        return self.collision_rect().collidepoint(pos)

    def draw(self, surface, fonts):
        lift = self.anim_ratio * -16
        current_front_y = self.cy + lift

        front_rect = pygame.Rect(self.cx - self.w // 2, int(current_front_y - self.h // 2), self.w, self.h)
        surface.blit(pygame.transform.smoothscale(self.img,(front_rect.w,front_rect.h)), front_rect)

class MapSelectUI:
    def __init__(self, game_state):
        self.width = game_state.width
        self.height = game_state.height
        self.fonts = self.load_fonts()
        self.hud_nodes = self.create_hud_nodes()
        self.cards = self.create_cards()
        self.pulse_radius = 0

    def load_fonts(self):
        font_path = os.path.join(os.path.dirname(__file__), "malgun.ttf")
        if not os.path.exists(font_path):
            font_path = None
        return {
            "title": pygame.font.Font(font_path, 38),
            "name": pygame.font.Font(font_path, 28),
            "desc": pygame.font.Font(font_path, 18),
        }

    def create_hud_nodes(self):
        nodes = []
        for _ in range(25):
            nodes.append(
                [
                    random.randint(40, self.width - 40),
                    random.randint(40, self.height - 40),
                    random.randint(0, 100),
                    random.randint(80, 180),
                ]
            )
        return nodes

    def create_cards(self):
        center_x = self.width // 2
        center_y = int(self.height * 0.55)
        gap = 220
        return [
            PremiumMapCard3D(center_x - gap, center_y, 185*2, 270*2, ui_imgs["ui_map_select_normal"], MAP_MAIN),
            PremiumMapCard3D(center_x + gap, center_y, 185*2, 270*2, ui_imgs["ui_map_select_only_boss"], MAP_GLOW_EASY),
            PremiumMapCard3D(50, 50, 50, 50, ui_imgs["ui_back_btn"], -1),
        ]

    def update(self, mouse_pos):
        self.pulse_radius = (self.pulse_radius + 2) % 400
        for card in self.cards:
            card.update(mouse_pos)

    def handle_click(self, pos, game_state):
        for card in self.cards:
            if card.is_clicked(pos):
                game_state.selected_map = card.map_id
                if card.map_id == -1:
                    ev.emit(ev.RESET, {"state": -1})
                else:
                    ev.emit(ev.RESET, {"state": 1})
                return

    def draw(self, screen):
        screen.fill(BG_COLOR)

        title_y = int(self.height * 0.12)
        screen.blit(ui_imgs["ui_map_select_title"], ui_imgs["ui_map_select_title"].get_rect(center=(self.width // 2, title_y)))

        for card in self.cards:
            card.draw(screen, self.fonts)


def init(game_state):
    global map_ui
    map_ui = MapSelectUI(game_state)


def do(screen, game_state):
    if map_ui is None:
        init(game_state)

    mouse_pos = pygame.mouse.get_pos()
    map_ui.update(mouse_pos)
    map_ui.draw(screen)

    for event in ev.poll(ev.MOUSE_CLICK):
        map_ui.handle_click(event["pos"], game_state)
