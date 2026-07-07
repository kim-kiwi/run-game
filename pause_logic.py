import os

import pygame

import ev


game_state = None
font_button = None
font_title = None
pause_button = None
continue_button = None
restart_button = None
menu_button = None
paused = False
snapshot = None
transition_action = None
transition_width = 0


PANEL_BG = (28, 31, 39)
PANEL_BORDER = (135, 142, 158)
BUTTON_BG = (58, 64, 78)
BUTTON_HOVER = (84, 92, 110)
BUTTON_BORDER = (170, 178, 194)
TEXT_COLOR = (246, 248, 252)
DIM_COLOR = (0, 0, 0, 120)
TRANSITION_SPEED = 70


class SmallButton:
    def __init__(self, rect, label=""):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.hovered = False

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def draw(self, screen):
        color = BUTTON_HOVER if self.hovered else BUTTON_BG
        pygame.draw.rect(screen, color, self.rect, border_radius=7)
        pygame.draw.rect(screen, BUTTON_BORDER, self.rect, 1, border_radius=7)

        if self.label:
            text = font_button.render(self.label, True, TEXT_COLOR)
            screen.blit(text, text.get_rect(center=self.rect.center))
        else:
            bar_w = max(4, self.rect.width // 7)
            bar_h = self.rect.height // 2
            gap = max(5, self.rect.width // 8)
            center_x, center_y = self.rect.center
            left = pygame.Rect(center_x - gap - bar_w, center_y - bar_h // 2, bar_w, bar_h)
            right = pygame.Rect(center_x + gap, center_y - bar_h // 2, bar_w, bar_h)
            pygame.draw.rect(screen, TEXT_COLOR, left, border_radius=2)
            pygame.draw.rect(screen, TEXT_COLOR, right, border_radius=2)


def init(gs):
    global game_state, font_button, font_title, pause_button, continue_button, restart_button, menu_button
    global paused, snapshot, transition_action, transition_width

    game_state = gs
    current_path = os.path.dirname(__file__)
    font_path = os.path.join(current_path, "malgun.ttf")
    if not os.path.exists(font_path):
        font_path = None

    font_button = pygame.font.Font(font_path, 22)
    font_title = pygame.font.Font(font_path, 28)

    margin = 16
    size = 44
    pause_button = SmallButton((game_state.width - size - margin, margin, size, size))

    panel_w = 470
    button_w = 120
    button_h = 48
    panel_x = game_state.width // 2 - panel_w // 2
    panel_y = game_state.height // 2 - 82
    gap = 20
    first_x = panel_x + (panel_w - button_w * 3 - gap * 2) // 2
    continue_button = SmallButton((first_x, panel_y + 98, button_w, button_h), "계속하기")
    restart_button = SmallButton((first_x + button_w + gap, panel_y + 98, button_w, button_h), "다시시작")
    menu_button = SmallButton((first_x + (button_w + gap) * 2, panel_y + 98, button_w, button_h), "메뉴화면")

    paused = False
    snapshot = None
    transition_action = None
    transition_width = 0


def is_paused():
    return paused


def _draw_modal(screen):
    dim = pygame.Surface((game_state.width, game_state.height), pygame.SRCALPHA)
    dim.fill(DIM_COLOR)
    screen.blit(dim, (0, 0))

    panel = pygame.Rect(game_state.width // 2 - 235, game_state.height // 2 - 82, 470, 170)
    pygame.draw.rect(screen, PANEL_BG, panel, border_radius=10)
    pygame.draw.rect(screen, PANEL_BORDER, panel, 1, border_radius=10)

    title = font_title.render("게임을 어떻게 할까요?", True, TEXT_COLOR)
    screen.blit(title, title.get_rect(center=(panel.centerx, panel.top + 46)))

    continue_button.draw(screen)
    restart_button.draw(screen)
    menu_button.draw(screen)


def _start_transition(action):
    global transition_action, transition_width
    transition_action = action
    transition_width = 0


def _finish_transition():
    global paused, snapshot, transition_action, transition_width

    action = transition_action
    paused = False
    snapshot = None
    transition_action = None
    transition_width = 0
    pygame.mixer.music.stop()

    if action == "restart":
        ev.emit(ev.RESET, {"state": 1})
    elif action == "menu":
        ev.emit(ev.RESET, {"state": 0})


def _draw_transition(screen):
    global transition_width
    transition_width = min(game_state.width+100, transition_width + TRANSITION_SPEED)
    pygame.draw.rect(screen, (0, 0, 0), (0, 0, transition_width, game_state.height))
    if transition_width >= game_state.width+100:
        _finish_transition()


def _handle_modal_click(pos):
    global paused, snapshot

    if continue_button.is_clicked(pos):
        paused = False
        snapshot = None
        pygame.mixer.music.unpause()
        return

    if transition_action is not None:
        return

    if restart_button.is_clicked(pos):
        _start_transition("restart")
        return

    if menu_button.is_clicked(pos):
        _start_transition("menu")


def draw_paused(screen):
    mouse_pos = pygame.mouse.get_pos()
    continue_button.update(mouse_pos)
    restart_button.update(mouse_pos)
    menu_button.update(mouse_pos)

    if snapshot is not None:
        screen.blit(snapshot, (0, 0))

    _draw_modal(screen)

    if transition_action is not None:
        _draw_transition(screen)
        return

    for event in ev.poll(ev.MOUSE_CLICK):
        _handle_modal_click(event["pos"])


def do(screen):
    global paused, snapshot

    mouse_pos = pygame.mouse.get_pos()
    pause_button.update(mouse_pos)
    pause_button.draw(screen)

    for event in ev.poll(ev.MOUSE_CLICK):
        if pause_button.is_clicked(event["pos"]):
            snapshot = screen.copy()
            paused = True
            pygame.mixer.music.pause()
