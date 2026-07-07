import math
import os
import json
import random
import sys

import pygame

import ev


gameState=None

BG_COLOR = (255,255,255)
GRID_BASE = (72, 80, 96)

BLOCK_TOP = (48, 52, 65)
BLOCK_SIDE = (28, 30, 40)
BLOCK_HOVER_T = (68, 80, 105)
BLOCK_HOVER_S = (38, 45, 65)

NAME_PANEL_BG = (20, 24, 34)

TEXT_MAIN = (245, 248, 255)
TEXT_MUTED = (130, 135, 150)
TEXT_DEPTH = (12, 14, 20)

COLOR_JIYUL = (0, 210, 255)
COLOR_EUNYUL = (46, 204, 113)
COLOR_MINSEO = (255, 46, 99)
COLOR_YOUNGWON = (168, 85, 247)

COLOR_PLAY_HOVER_TOP = (75, 82, 96)
COLOR_PLAY_HOVER_EDGE = (190, 198, 212)

ui_music_started = False
settings_open = False
audio_settings = {"music": 0.6, "sfx": 0.6}
_registered_sfx_sounds = []

current_path=os.path.dirname(__file__)
image_path=os.path.join(current_path,"assets","images")
sound_path=os.path.join(current_path,"assets","sounds")
ui_imgs={}
ui_imgs["ui_play_btn"]=pygame.image.load(os.path.join(image_path,"ui_play_btn.png")).convert_alpha()
ui_imgs["ui_setting_btn"]=pygame.image.load(os.path.join(image_path,"ui_setting_btn.png")).convert_alpha()
ui_imgs["ui_player_model"]=pygame.image.load(os.path.join(image_path,"ui_player_model.png")).convert_alpha()
ui_imgs["ui_playtime_panel"]=pygame.image.load(os.path.join(image_path,"ui_playtime_panel.png")).convert_alpha()
settings_file = os.path.join(current_path, "ui_settings.json")


def _load_settings():
    global audio_settings
    if not os.path.exists(settings_file):
        return
    try:
        with open(settings_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        audio_settings["music"] = max(0.0, min(1.0, float(data.get("music", audio_settings["music"]))))
        audio_settings["sfx"] = max(0.0, min(1.0, float(data.get("sfx", audio_settings["sfx"]))))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        pass


def _save_settings():
    try:
        with open(settings_file, "w", encoding="utf-8") as f:
            json.dump(audio_settings, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def register_sfx_sound(sound):
    if sound is None:
        return None
    _registered_sfx_sounds.append(sound)
    try:
        sound.set_volume(audio_settings["sfx"])
    except pygame.error:
        pass
    return sound


def apply_settings():
    _apply_settings()


def _apply_settings():
    try:
        pygame.mixer.music.set_volume(audio_settings["music"])
        seen = set()
        for sound in _registered_sfx_sounds:
            if id(sound) in seen:
                continue
            seen.add(id(sound))
            try:
                sound.set_volume(audio_settings["sfx"])
            except pygame.error:
                pass
        for module in list(sys.modules.values()):
            module_dict = getattr(module, "__dict__", None)
            if not module_dict:
                continue
            for value in module_dict.values():
                if not isinstance(value, pygame.mixer.Sound):
                    continue
                if id(value) in seen:
                    continue
                seen.add(id(value))
                try:
                    value.set_volume(audio_settings["sfx"])
                except pygame.error:
                    pass
    except pygame.error:
        pass


def _set_music_volume(value):
    audio_settings["music"] = max(0.0, min(1.0, float(value)))
    _apply_settings()
    _save_settings()


def _set_sfx_volume(value):
    audio_settings["sfx"] = max(0.0, min(1.0, float(value)))
    _apply_settings()
    _save_settings()

def _play_ui_music():
    global ui_music_started
    if ui_music_started:
        return

    music_path = os.path.join(os.path.dirname(__file__), "assets", "sounds", "ui_music.mp3")
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.play(-1)
    ui_music_started = True


def stop_ui_music():
    global ui_music_started
    if ui_music_started:
        pygame.mixer.music.fadeout(250)
        ui_music_started = False


class NameInfoPanel:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, surface, fonts, text, sub_text, theme_color):
        pygame.draw.rect(surface, NAME_PANEL_BG, self.rect, border_radius=10)
        pygame.draw.rect(
            surface,
            theme_color,
            (self.rect.left, self.rect.top, 5, self.rect.height),
            border_radius=10,
        )

        t_surf = fonts["medium"].render(text, True, TEXT_MAIN)
        surface.blit(t_surf, t_surf.get_rect(left=self.rect.left + 22, top=self.rect.top + 15))

        s_surf = fonts["small"].render(sub_text, True, TEXT_MUTED)
        surface.blit(s_surf, s_surf.get_rect(left=self.rect.left + 22, top=self.rect.top + 48))


class SlimBlockButton3D:
    def __init__(self, x, y, w, h, img, is_play=False):
        self.cx = x + w // 2
        self.cy = y + h // 2
        self.w = w
        self.h = h
        self.img=img
        self.is_play = is_play
        self.hovered = False
        self.press_ratio = 0.0

    def collision_rect(self):
        return pygame.Rect(self.cx - self.w // 2, self.cy - self.h // 2, self.w, self.h + 8)

    def update(self, mouse_pos):
        self.hovered = self.collision_rect().collidepoint(mouse_pos)
        target = 1.0 if self.hovered else 0.0
        self.press_ratio += (target - self.press_ratio) * 0.25

    def is_clicked(self, pos):
        return self.collision_rect().collidepoint(pos)

    def draw_3d_text(self, surface, text, font, center_pos, color, depth=3):
        cx, cy = center_pos
        for i in range(depth, 0, -1):
            s_surf = font.render(text, True, TEXT_DEPTH)
            surface.blit(s_surf, s_surf.get_rect(center=(cx + i, cy + i)))

        m_surf = font.render(text, True, color)
        surface.blit(m_surf, m_surf.get_rect(center=center_pos))

    def draw(self, surface, fonts):
        max_press_dist = 6
        current_top_y = self.cy + (self.press_ratio * max_press_dist)

        top_color = BLOCK_HOVER_T if self.hovered else BLOCK_TOP
        side_color = BLOCK_HOVER_S if self.hovered else BLOCK_SIDE
        edge_color = GRID_BASE
        text_color = TEXT_MAIN

        if self.is_play and self.hovered:
            top_color = COLOR_PLAY_HOVER_TOP
            edge_color = COLOR_PLAY_HOVER_EDGE
            text_color = COLOR_PLAY_HOVER_EDGE

        block_thickness = 8

        side_rect = pygame.Rect(
            self.cx - self.w // 2,
            self.cy - self.h // 2 + block_thickness,
            self.w,
            self.h,
        )
        surface.blit(pygame.transform.smoothscale(self.img, (self.w,self.h)), side_rect)
        # pygame.draw.rect(surface, side_color, side_rect, border_radius=10)

        # top_rect = pygame.Rect(
            # self.cx - self.w // 2,
            # int(current_top_y - self.h // 2),
            # self.w,
            # self.h,
        # )
        # pygame.draw.rect(surface, top_color, top_rect, border_radius=10)
        # pygame.draw.rect(surface, edge_color, top_rect, 2, border_radius=10)

        # use_font = fonts["large"] if self.is_play else fonts["medium"]
        # self.draw_3d_text(surface, self.text, use_font, (self.cx, int(current_top_y)), text_color)


class SettingsPopup:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.close_rect = pygame.Rect(self.rect.right - 38, self.rect.top + 12, 26, 26)
        self.music_bar = pygame.Rect(self.rect.left + 34, self.rect.top + 82+20, self.rect.width - 68, 18)
        self.sfx_bar = pygame.Rect(self.rect.left + 34, self.rect.top + 148+20, self.rect.width - 68, 18)

    def _value_from_pos(self, bar, pos_x):
        if bar.width <= 0:
            return 0.0
        return max(0.0, min(1.0, (pos_x - bar.left) / bar.width))

    def handle_click(self, pos):
        if self.close_rect.collidepoint(pos):
            return "close"
        if self.music_bar.collidepoint(pos):
            _set_music_volume(self._value_from_pos(self.music_bar, pos[0]))
            return "music"
        if self.sfx_bar.collidepoint(pos):
            _set_sfx_volume(self._value_from_pos(self.sfx_bar, pos[0]))
            return "sfx"
        return None

    def draw_bar(self, surface, fonts, bar, label, value):
        label_surf = fonts["small"].render(label, True, (0, 0, 0))
        surface.blit(label_surf, label_surf.get_rect(left=bar.left, top=bar.top - 32))
        pygame.draw.rect(surface, (0, 0, 0), bar, 2, border_radius=6)
        fill = pygame.Rect(bar.left, bar.top, int(bar.width * value), bar.height)
        if fill.width > 0:
            pygame.draw.rect(surface, (0, 0, 0), fill, border_radius=6)
        knob_x = bar.left + int(bar.width * value)
        pygame.draw.circle(surface, (255, 255, 255), (knob_x, bar.centery), 10)
        pygame.draw.circle(surface, (0, 0, 0), (knob_x, bar.centery), 10, 2)

    def draw(self, surface, fonts):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 150))
        surface.blit(overlay, (0, 0))
        pygame.draw.rect(surface, (250, 250, 250), self.rect, border_radius=14)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, 4, border_radius=14)
        title = fonts["medium"].render("설정", True, (0, 0, 0))
        surface.blit(title, title.get_rect(left=self.rect.left + 16, top=self.rect.top + 14))
        pygame.draw.rect(surface, (0, 0, 0), self.close_rect, 2, border_radius=6)
        close_text = fonts["small"].render("X", True, (0, 0, 0))
        surface.blit(close_text, close_text.get_rect(center=self.close_rect.center))
        self.draw_bar(surface, fonts, self.music_bar, "배경음", audio_settings["music"])
        self.draw_bar(surface, fonts, self.sfx_bar, "효과음", audio_settings["sfx"])

class LobbyUI:
    def __init__(self, width, height, current_path):
        self.width = width
        self.height = height
        self.scale_x = width / 800
        self.scale_y = height / 600
        self.ui_scale = min(self.scale_x, self.scale_y)
        self.fonts = self.load_fonts(current_path)
        self.hud_nodes = self.create_hud_nodes()
        self.characters = [
            {"id": 1, "name": "문지율", "theme": COLOR_JIYUL, "desc": "TACTICAL ANALYST"},
            {"id": 2, "name": "김은율", "theme": COLOR_EUNYUL, "desc": "ECO SPEEDSTER"},
            {"id": 3, "name": "곽민서", "theme": COLOR_MINSEO, "desc": "CRIMSON VANGUARD"},
            {"id": 4, "name": "김영원", "theme": COLOR_YOUNGWON, "desc": "ETERNAL SHADOW"},
        ]
        self.current_idx = 0
        self.tick = 0
        self.create_layout()

    def sx(self, value):
        return int(value * self.scale_x)

    def sy(self, value):
        return int(value * self.scale_y)

    def ss(self, value):
        return max(1, int(value * self.ui_scale))

    def load_fonts(self, current_path):
        font_path = os.path.join(current_path, "malgun.ttf")
        if not os.path.exists(font_path):
            font_path = None

        fonts = {
            "large": pygame.font.Font(font_path, self.ss(36)),
            "medium": pygame.font.Font(font_path, self.ss(24)),
            "small": pygame.font.Font(font_path, self.ss(15)),
        }
        fonts["large"].set_bold(True)
        fonts["medium"].set_bold(True)
        return fonts

    def create_hud_nodes(self):
        nodes = []
        for _ in range(24):
            nodes.append(
                [
                    random.randint(self.sx(30), self.width - self.sx(30)),
                    random.randint(self.sy(30), self.height - self.sy(30)),
                    random.randint(0, 100),
                ]
            )
        return nodes

    def create_layout(self):
        self.panel_name_indicator = NameInfoPanel(self.sx(40), self.sy(40), self.sx(240), self.sy(75))
        self.btn_settings = SlimBlockButton3D(self.sx(660), self.sy(40), self.sx(48), self.sy(48), ui_imgs["ui_setting_btn"])
        self.btn_play = SlimBlockButton3D(self.sx(550), self.sy(485), self.sx(210), self.sy(75), ui_imgs["ui_play_btn"], True)
        # self.btn_prev = SlimBlockButton3D(self.sx(210), self.sy(290), self.sx(50), self.sy(50), "◀")
        # self.btn_next = SlimBlockButton3D(self.sx(540), self.sy(290), self.sx(50), self.sy(50), "▶")
        self.buttons = [self.btn_settings, self.btn_play]

    def handle_event(self, event, mouse_pos):
        current_char = self.characters[self.current_idx]

        if self.btn_play.is_clicked(mouse_pos):
            gameState.selected_character = current_char
            stop_ui_music()
            ev.emit(ev.STATE_CHANGE, {"state": 3})
            print(f"[DEPLOY] {current_char['name']} 팀 편성을 완료하고 맵 선택으로 이동.")
        elif self.btn_settings.is_clicked(mouse_pos):
            print("설정 창 열기")

    def draw_android_stickman(self, surface, cx, cy, theme_color):
        # metal_dark = (40, 44, 54)
        # metal_light = (215, 220, 235)
        # line_dark = self.ss(8)
        # line_light = self.ss(4)
        surface.blit(ui_imgs["ui_player_model"], ui_imgs["ui_player_model"].get_rect(center=(cx,cy)))

        # pygame.draw.line(surface, metal_dark, (cx, cy + self.sy(10)), (cx - self.sx(22), cy + self.sy(65)), line_dark)
        # pygame.draw.line(surface, metal_dark, (cx, cy + self.sy(10)), (cx + self.sx(22), cy + self.sy(65)), line_dark)
        # pygame.draw.line(surface, metal_light, (cx, cy + self.sy(10)), (cx - self.sx(22), cy + self.sy(65)), line_light)
        # pygame.draw.line(surface, metal_light, (cx, cy + self.sy(10)), (cx + self.sx(22), cy + self.sy(65)), line_light)

        # pygame.draw.line(surface, metal_dark, (cx, cy - self.sy(55)), (cx, cy + self.sy(10)), self.ss(12))
        # pygame.draw.line(surface, metal_light, (cx, cy - self.sy(53)), (cx, cy + self.sy(8)), self.ss(8))
        # pygame.draw.circle(surface, theme_color, (cx, cy - self.sy(30)), self.ss(6))

        # pygame.draw.line(surface, metal_dark, (cx, cy - self.sy(42)), (cx - self.sx(35), cy - self.sy(15)), self.ss(7))
        # pygame.draw.line(surface, metal_dark, (cx, cy - self.sy(42)), (cx + self.sx(35), cy - self.sy(15)), self.ss(7))
        # pygame.draw.line(surface, metal_light, (cx, cy - self.sy(42)), (cx - self.sx(35), cy - self.sy(15)), self.ss(3))
        # pygame.draw.line(surface, metal_light, (cx, cy - self.sy(42)), (cx + self.sx(35), cy - self.sy(15)), self.ss(3))

        # pygame.draw.circle(surface, metal_dark, (cx, cy - self.sy(78)), self.ss(20))
        # pygame.draw.circle(surface, metal_light, (cx, cy - self.sy(78)), self.ss(16))
        # pygame.draw.rect(
        #     surface,
        #     theme_color,
        #     (cx - self.sx(10), cy - self.sy(83), self.sx(20), self.sy(6)),
        #     border_radius=2,
        # )

    def draw(self, screen, mouse_pos):
        self.tick += 1
        current_char = self.characters[self.current_idx]

        for button in self.buttons:
            button.update(mouse_pos)

        screen.fill(BG_COLOR)

        stage_x, stage_y, stage_w, stage_h = self.sx(240), self.sy(400), self.sx(320), self.sy(90)
        pygame.draw.ellipse(screen, (34, 38, 52), (stage_x, stage_y, stage_w, stage_h))

        self.draw_android_stickman(screen, self.width // 2, self.sy(345), current_char["theme"])

        # for i in range(len(self.characters)):
        #     bar_w, bar_h = self.sx(28), self.sy(5)
        #     bar_x = (self.width // 2 - self.sx(70)) + (i * self.sx(38))
        #     bar_color = current_char["theme"] if i == self.current_idx else (35, 42, 58)
        #     pygame.draw.rect(screen, bar_color, (bar_x, self.sy(505), bar_w, bar_h), border_radius=2)

        # self.panel_name_indicator.draw(screen, self.fonts, current_char["name"], current_char["desc"], current_char["theme"])
        # pygame.draw.rect(screen, (0,0,0), (50,50,512,256), 5)
        # self.panel_name_indicator = NameInfoPanel(self.sx(40), self.sy(40), self.sx(240), self.sy(75))
        screen.blit(ui_imgs["ui_playtime_panel"], (self.sx(40), self.sy(40), self.sx(240), self.sy(75)))
        h=gameState.playtime//(60*60)
        m=gameState.playtime%(60*60)//(60)
        s=gameState.playtime%(60*60)%(60)
        s_surf = self.fonts["medium"].render(f"{h:02.0f}시간 {m:02.0f}분 {s:02.0f}초", True, (0,0,0))
        screen.blit(s_surf, s_surf.get_rect(left=self.sx(70), top=self.sy(135)))

        for button in self.buttons:
            button.draw(screen, self.fonts)


def init(game_state):
    global ui_music_started, gameState
    ui_music_started = False
    current_path = os.path.dirname(__file__)
    gameState=game_state
    game_state.lobby_ui = LobbyUI(game_state.width, game_state.height, current_path)


def do(screen, game_state):
    _play_ui_music()
    game_state.lobby_ui.draw(screen, pygame.mouse.get_pos())
    for event in ev.poll(ev.MOUSE_CLICK):
        game_state.lobby_ui.handle_event(event, event["pos"])


_orig_lobby_draw = LobbyUI.draw
_orig_lobby_handle_event = LobbyUI.handle_event


def _ensure_settings_popup(lobby_ui):
    popup = getattr(lobby_ui, "_settings_popup", None)
    if popup is None:
        popup_w = lobby_ui.sx(360)
        popup_h = lobby_ui.sy(220)
        popup_x = (lobby_ui.width - popup_w) // 2
        popup_y = (lobby_ui.height - popup_h) // 2
        popup = SettingsPopup(popup_x, popup_y, popup_w, popup_h)
        lobby_ui._settings_popup = popup
    return popup


def _wrapped_handle_event(self, event, mouse_pos, game_state=None):
        global settings_open
        if settings_open:
            popup = _ensure_settings_popup(self)
            result = popup.handle_click(event["pos"])
            if result == "close":
                settings_open = False
            return

        if self.btn_settings.is_clicked(mouse_pos):
            settings_open = True
            _ensure_settings_popup(self)
            return

        return _orig_lobby_handle_event(self, event, mouse_pos)


def _wrapped_draw(self, screen, mouse_pos):
    _orig_lobby_draw(self, screen, mouse_pos)
    if settings_open:
        popup = _ensure_settings_popup(self)
        popup.draw(screen, self.fonts)


def init(game_state):
    global ui_music_started, gameState, settings_open
    ui_music_started = False
    settings_open = False
    current_path = os.path.dirname(__file__)
    gameState = game_state
    _load_settings()
    _apply_settings()
    game_state.lobby_ui = LobbyUI(game_state.width, game_state.height, current_path)


LobbyUI.handle_event = _wrapped_handle_event
LobbyUI.draw = _wrapped_draw
