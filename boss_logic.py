import os
import random

import pygame

import basketball_logic
import camera_logic
import circle_effect_logic
import debris_logic
import eraser_spike_logic
import ev
import hitbox_logic
import hp_dot_logic
import murasaki_logic
import pan_logic
from player_logic import IMAGE_DIR
import player_logic
import pot_logic
import punch_logic
import smoke_burst_logic
import smoke_particle_logic
import stage_manager_logic
import sword_dot_logic
import test_spike
import tween_logic
from utils import GameState, Vector, blit, draw_rect
import volleyball_logic
import warning_area_logic
import weakness_impact_logic

bosses=[]
boss_fades=[]
tick=0
current_path=os.path.dirname(__file__)
imgs={}
boss_teacher_path=os.path.join(current_path,"assets","boss_teacher")
image_path=os.path.join(current_path,"assets","images")
sound_path=os.path.join(current_path,"assets","sounds")

스윽 = pygame.mixer.Sound(os.path.join(sound_path, "스윽.wav"))
슈웅 = pygame.mixer.Sound(os.path.join(sound_path, "슈-웅.wav"))
꽝 = pygame.mixer.Sound(os.path.join(sound_path, "꽝-.wav"))
삐리리리리리리 = pygame.mixer.Sound(os.path.join(sound_path, "삐리리리리리리.wav"))
슈욱 = pygame.mixer.Sound(os.path.join(sound_path, "슈욱.wav"))
스윽 = pygame.mixer.Sound(os.path.join(sound_path, "스윽.wav"))
에잇 = pygame.mixer.Sound(os.path.join(sound_path, "에잇.wav"))
아아아 = pygame.mixer.Sound(os.path.join(sound_path, "아아아!!!.wav"))
아오아카무라사키슝 = pygame.mixer.Sound(os.path.join(sound_path, "아오아카무라사키퓽~.wav"))

auto_cnt=0
def auto():
    global auto_cnt
    auto_cnt+=1
    return auto_cnt
class State:
    INCOMING=auto()
    DEFAULT=auto()
    THROW_PENS_READY=auto()
    THROW_PENS_SHOOT=auto()
    LOSS=auto()
    BIG_DOWN_READY=auto()
    BIG_DOWN_SHOOT=auto()
    PUNCH_RUSH_READY=auto()
    PUNCH_RUSH_SHOOT=auto()
    WAITING=auto()
    MURASAKI=auto()

SEC=60

THROW_PENS_SCALE_DURATION = 1.0 * SEC
THROW_PENS_X_SCALE_END = 0.82

boss_patterns=[
    State.THROW_PENS_READY, State.BIG_DOWN_READY, State.PUNCH_RUSH_READY,
    State.WAITING         , State.MURASAKI
]
boss_patterns_weight=[
    1                     , 1                   , 1.1,
    1                     , 1.1
]
BOSS_MAX_HP = 600

def uniform_exclude_range(n, m, i, j):
    left_len = max(0.0, i - n)
    right_len = max(0.0, m - j)

    total = left_len + right_len
    if total <= 0:
        raise ValueError("생성 가능한 범위가 없음")

    r = random.uniform(0, total)

    if r < left_len:
        return n + r
    else:
        return j + (r - left_len)

def get_boss():
    return bosses[0] if bosses else None


def has_boss():
    return get_boss() is not None


def get_boss_hp():
    boss = get_boss()
    return boss.hp if boss else 0


def get_boss_max_hp():
    return BOSS_MAX_HP

def image_blend_color(image, new_color):
    colored_image = pygame.Surface(image.get_size()).convert_alpha()
    colored_image.fill(new_color)

    output_image = image.copy()
    output_image.blit(colored_image, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    return output_image

def damage_boss(amount=1):
    boss = get_boss()
    if not boss:
        return False
    boss.hp = max(0, boss.hp - amount)
    boss.dmg_tweens=[
        tween_logic.Tween( boss.scale, "x", 1.0, 0.95, 0.05*SEC, tween_logic.ease_out_cubic )
            .add_step( 0.95, 1.0, 0.1*SEC, tween_logic.ease_out_back ),
        tween_logic.Tween( boss.scale, "y", 1.0, 0.95, 0.05*SEC, tween_logic.ease_out_cubic )
            .add_step( 0.95, 1.0, 0.1*SEC, tween_logic.ease_out_back ),
        tween_logic.Tween( boss.color, 1, 255, 0, 0.05*SEC, tween_logic.ease_out_cubic, int )
            .add_step( 0, 255, 0.1*SEC, tween_logic.ease_out_cubic ),
        tween_logic.Tween( boss.color, 2, 255, 0, 0.05*SEC, tween_logic.ease_out_cubic, int )
            .add_step( 0, 255, 0.1*SEC, tween_logic.ease_out_cubic )
    ]
    camera_logic.shake(50,20,0.5*SEC)
    return True

class Fade:
    def __init__(self, pos, surf, time):
        self.pos=pos.copy()
        self.surf=surf.copy()
        self.init_time=time
        self.time=time
    def update(self):
        self.pos.x-=50
        self.time-=1
        self.surf.set_alpha(255*(self.time/self.init_time))
        if self.time < 0:
            return False
        return True
    def draw(self, screen):
        screen.blit(self.surf, self.surf.get_rect(center=camera_logic.world_point(*self.pos)))

auto_sec=0
def auto(sec, reset=False):
    global auto_sec
    if reset:
        auto_sec=sec
    else:
        auto_sec+=sec
    return auto_sec
class Boss:
    wait_combo1=[
        [volleyball_logic.spawner(True),auto(0,True)],[volleyball_logic.spawner(False),auto(1.0*SEC)],[basketball_logic,auto(0.5*SEC)],
        [volleyball_logic.spawner(True),auto(0.5*SEC)],[volleyball_logic.spawner(False),auto(1.1*SEC)],[volleyball_logic.spawner(True),auto(1.1*SEC)],
        [volleyball_logic.spawner(True),auto(1.1*SEC)],[volleyball_logic.spawner(False),auto(1.1*SEC)],[volleyball_logic.spawner(True),auto(1.1*SEC)],
        [volleyball_logic.spawner(False),auto(1.1*SEC)],[volleyball_logic.spawner(True),auto(1.1*SEC)],[volleyball_logic.spawner(True),auto(1.1*SEC)],
        [volleyball_logic.spawner(True),auto(1.1*SEC)],[volleyball_logic.spawner(False),auto(1.1*SEC)],[volleyball_logic.spawner(False),auto(1.1*SEC)],
    ]
    wait_combo2=[
        [eraser_spike_logic,auto(0,True)], [test_spike,auto(0.6*SEC)],
        [eraser_spike_logic,auto(0.6*SEC)], [test_spike,auto(0.6*SEC)],
        [eraser_spike_logic,auto(0.6*SEC)], [test_spike,auto(0.6*SEC)],
        [eraser_spike_logic,auto(0.6*SEC)], [test_spike,auto(0.6*SEC)],
        [eraser_spike_logic,auto(0.6*SEC)], [test_spike,auto(0.6*SEC)],
    ]
    wait_combos=[wait_combo1,wait_combo2]
    def __init__(self):
        self.state=State.INCOMING
        self.pos=Vector(1000,1250)
        self.timer=0
        self.hp = BOSS_MAX_HP
        self.scale = Vector(1.0, 1.0)
        self.scale_tween = None
        self.state_change_tween = None
        self.dmg_tweens = []
        self.color = [255,255,255]
        self.punch_combo = ["boss_punch","boss_punch_ready","boss_down","boss_ready_down"]
        self.punch_combo_idx = 0
        self.safe_area = None
        self.safe_area_dir = 3
        self.used_murasaki = False
        self.current_wait_combo = []
        self.cnt=0
        pass
    def set_state(self,state):
        self.timer=0
        self.state=state
        self.state_change_tween = tween_logic.Tween( self.scale, "y", 1.0, 0.82, 0.08 * SEC, tween_logic.ease_out_cubic
            ).add_step( 0.82, 1.0, 0.25 * SEC, tween_logic.ease_out_back )
        if state == State.THROW_PENS_READY:
            self.scale.x = THROW_PENS_X_SCALE_END
            self.scale.y = 1.0
            self.scale_tween = tween_logic.Tween( self.scale, "x", 1.0, THROW_PENS_X_SCALE_END, 1*SEC, tween_logic.ease_out_cubic )
        elif state == State.THROW_PENS_SHOOT:
            self.scale.x = 1.0
            self.scale.y = 1.0
            self.scale_tween = tween_logic.Tween( self.scale, "x", THROW_PENS_X_SCALE_END, 1.0, 0.1*SEC, tween_logic.ease_out_back )
        else:
            self.scale.x = 1.0
            self.scale.y = 1.0
            self.scale_tween = None
        return state
    def current_image(self):
        img=image_blend_color(imgs[self.img],self.color)
        scaled_w = max(1, int(round(img.get_width() * self.scale.x)))
        scaled_h = max(1, int(round(img.get_height() * self.scale.y)))
        scaled = pygame.transform.smoothscale(img, (scaled_w, scaled_h))
        return scaled
    def update(self):
        if self.state_change_tween:
            self.state_change_tween.step()
        if self.scale_tween:
            self.scale_tween.step()
        if self.dmg_tweens:
            [x.step() for x in self.dmg_tweens]
        match self.state:
            case State.INCOMING:
                self.img = "boss_basic"
                if self.pos.y <= 500:
                    self.set_state(State.DEFAULT)
                self.pos.y-=10
                camera_logic.set_transform(offset=(random.randint(-10,10),random.randint(-10,10)))
            case State.DEFAULT:
                self.img = "boss_basic"
                if random.randint(1,500)==1:
                    hp_dot_logic.do_spawn()
                if self.timer>0.5*SEC:
                    # self.set_state(boss_patterns[self.cnt])
                    # self.cnt+=1
                    # self.cnt%=len(boss_patterns)
                    if self.used_murasaki:
                        while self.set_state(random.choices(boss_patterns,weights=boss_patterns_weight,k=1)[0]) == State.PUNCH_RUSH_READY:
                            pass
                    else:
                        self.set_state(random.choices(boss_patterns,weights=boss_patterns_weight,k=1)[0])
                    self.used_murasaki=False
            case State.THROW_PENS_READY:
                if self.timer==1:
                    스윽.play()
                self.img = "boss_throw_pen"
                if self.timer>1.0*SEC:
                    pan_logic.do_spawn()
                    self.set_state(State.THROW_PENS_SHOOT)
            case State.THROW_PENS_SHOOT:
                if self.timer==1:
                    에잇.play()
                self.img = "boss_throw_pen_shoot"
                if self.timer>1*SEC:
                    self.set_state(State.DEFAULT)
            case State.BIG_DOWN_READY:
                if self.timer==1:
                    슈웅.play()
                if self.timer==1:
                    warning_area_logic.do_spawn(Vector(gameState.width*0.5,650),Vector(gameState.width,300),time=0.5*SEC)
                self.img = "boss_ready_big_down"
                if self.timer>1.5*SEC:
                    self.set_state(State.BIG_DOWN_SHOOT)
            case State.BIG_DOWN_SHOOT:
                if self.timer==1:
                    꽝.play()
                    camera_logic.shake(35,50,0.5*SEC)
                    def dmg_plr():
                        ev.emit(ev.PLR_DMG,{"dmg":100})
                    hitbox_logic.do_spawn(Vector(gameState.width*0.5,650),Vector(gameState.width,300),time=0.1*SEC,trigger=dmg_plr)
                    for _ in range(100):
                        debris_logic.do_spawn(pos=Vector(random.uniform(0,gameState.width),1000),vel=Vector(0,random.uniform(-30,-10)))
                    for _ in range(20):
                        smoke_burst_logic.do_spawn(pos=Vector(random.uniform(0,gameState.width),1000),vel=Vector(0,random.uniform(-30,-10)))
                self.img = "boss_big_down"
                if self.timer>1*SEC:
                    self.set_state(State.DEFAULT)
            case State.PUNCH_RUSH_READY:
                if self.timer==1:
                    삐리리리리리리.play()
                    random_pos=random.uniform(0,600)
                    self.safe_area = [random_pos,random_pos+200]
                self.img = "boss_punch_rush_ready"
                if self.timer>1*SEC:
                        self.set_state(State.PUNCH_RUSH_SHOOT)
            case State.PUNCH_RUSH_SHOOT:
                assert self.safe_area is not None
                self.safe_area[0]+=self.safe_area_dir
                self.safe_area[1]+=self.safe_area_dir
                if self.safe_area[1] > 800 or self.safe_area[0] < 0 or random.randint(0,100)==0:
                    self.safe_area_dir*=-1
                if self.timer%6==0:
                    슈욱.play()
                    boss_fades.append(Fade(self.pos,image_blend_color(self.current_image(),(115, 220, 255)),0.5*SEC))
                if self.timer%1==0:
                    for _ in range(1):
                        punch_pos=Vector(1000,random.uniform(350,750))
                        punch_logic.do_spawn(pos=punch_pos,target=Vector(0,uniform_exclude_range(100,700,self.safe_area[0]-50,self.safe_area[1]+50)))
                        circle_effect_logic.do_spawn(pos=Vector(675,punch_pos.y))
                    self.punch_combo_idx+=1
                    if self.punch_combo_idx >= len(self.punch_combo):
                        self.punch_combo_idx=0
                    self.img = self.punch_combo[self.punch_combo_idx]
                if self.timer>5*SEC:
                    self.safe_area=None
                    self.set_state(State.DEFAULT)
            case State.WAITING:
                if self.timer==1:
                    아아아.play()
                    weakness_impact_logic.do_spawn()
                    self.current_wait_combo=random.choice(self.wait_combos)
                if self.timer==1*SEC:
                    ev.emit(ev.PLR_MODE_CHANGE, {"mode": player_logic.Mode.NORMAL})
                if self.timer<1*SEC:
                    camera_logic.shake(100,10,1*SEC)
                    self.img = "boss_shouting2"
                else:
                    self.img = "boss_shouting"
                end_tick=max(self.current_wait_combo, key=lambda x: x[1])[1]+1*SEC
                for o in self.current_wait_combo:
                    if int(o[1]) == self.timer-1*SEC:
                        stage_manager_logic.spawn_scheduled(o[0])
                if self.timer>end_tick+2*SEC:
                    ev.emit(ev.PLR_MODE_CHANGE, {"mode": player_logic.Mode.SUPERMAN})
                    self.set_state(State.DEFAULT)
            case State.MURASAKI:
                self.img = "boss_throw_pen_shoot"
                if self.timer==1:
                    아오아카무라사키슝.play()
                    if random.randint(0,1):
                        hp_dot_logic.do_spawn()
                    murasaki_logic.do_spawn()
                if self.timer>1*SEC:
                    self.used_murasaki=True
                    self.set_state(State.DEFAULT)
            case State.LOSS:
                self.img = "boss_loss"
                if self.pos.y >= 1250:
                    ev.emit(ev.STATE_CHANGE, {"state": 7})
                    return False
                if self.timer>1.5*SEC:
                    self.pos.y+=10
                    camera_logic.set_transform(offset=(random.randint(-10,10),random.randint(-10,10)),zoom=1.05)
        if self.state != State.LOSS and self.hp <= 0:
            self.set_state(State.LOSS)
        self.timer+=1
        return True
    def draw(self,screen):
        img = self.current_image()
        if not img:
            return
        screen.blit(img, img.get_rect(center=camera_logic.world_point(self.pos.x, self.pos.y)))
        if self.safe_area:
            surf = pygame.Surface((500,self.safe_area[1]-self.safe_area[0]), pygame.SRCALPHA)
            pygame.draw.rect(surf, (0,255,0,200), surf.get_rect())
            pos = camera_logic.world_point(0,self.safe_area[0])
            screen.blit(surf, surf.get_rect(left=pos[0], top=pos[1]))
        return

def init(gs: GameState):
    global gameState,bosses,tick,imgs,boss_fades
    gameState=gs
    bosses=[]
    boss_fades=[]
    tick=0
    imgs["boss_basic"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_basic.png")).convert_alpha()
    imgs["boss_basic"]=pygame.transform.smoothscale(imgs["boss_basic"], (700,750))
    imgs["boss_throw_pen"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_throw.png")).convert_alpha()
    imgs["boss_throw_pen"]=pygame.transform.smoothscale(imgs["boss_throw_pen"], (700,750))
    imgs["boss_throw_pen_shoot"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_throw_pen.png")).convert_alpha()
    imgs["boss_throw_pen_shoot"]=pygame.transform.smoothscale(imgs["boss_throw_pen_shoot"], (700,750))
    imgs["boss_loss"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_loss.png")).convert_alpha()
    imgs["boss_loss"]=pygame.transform.smoothscale(imgs["boss_loss"], (700,750))
    imgs["boss_ready_big_down"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_ready_big_down.png")).convert_alpha()
    imgs["boss_ready_big_down"]=pygame.transform.smoothscale(imgs["boss_ready_big_down"], (700,750))
    imgs["boss_big_down"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_big_down.png")).convert_alpha()
    imgs["boss_big_down"]=pygame.transform.smoothscale(imgs["boss_big_down"], (700,750))
    imgs["redlight"]=pygame.image.load(os.path.join(IMAGE_DIR,"redlight.png")).convert_alpha()
    imgs["redlight"]=pygame.transform.smoothscale(imgs["redlight"], (300, 300))
    imgs["boss_punch_ready"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_punch_ready.png")).convert_alpha()
    imgs["boss_punch_ready"]=pygame.transform.smoothscale(imgs["boss_punch_ready"], (700,700))
    imgs["boss_punch"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_punch.png")).convert_alpha()
    imgs["boss_punch"]=pygame.transform.smoothscale(imgs["boss_punch"], (700,700))
    imgs["boss_ready_down"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_ready_down.png")).convert_alpha()
    imgs["boss_ready_down"]=pygame.transform.smoothscale(imgs["boss_ready_down"], (700,750))
    imgs["boss_down"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_down.png")).convert_alpha()
    imgs["boss_down"]=pygame.transform.smoothscale(imgs["boss_down"], (700,750))
    imgs["boss_punch_rush_ready"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_punch_rush_ready.png")).convert_alpha()
    imgs["boss_punch_rush_ready"]=pygame.transform.smoothscale(imgs["boss_punch_rush_ready"], (700,750))
    imgs["boss_shouting"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_shouting.png")).convert_alpha()
    imgs["boss_shouting"]=pygame.transform.smoothscale(imgs["boss_shouting"], (700,750))
    imgs["boss_shouting2"]=pygame.image.load(os.path.join(boss_teacher_path,"boss_shouting2.png")).convert_alpha()
    imgs["boss_shouting2"]=pygame.transform.smoothscale(imgs["boss_shouting2"], (700,750))
    return

def do_spawn():
    bosses.append(Boss())

def do(screen):
    if not gameState:
        return
    for event in ev.poll(ev.BOSS_DMG):
        damage_boss(event.get("amount", 1))
    for event in ev.poll(ev.BOSS_HEAL):
        boss = get_boss()
        if boss:
            boss.hp = min(BOSS_MAX_HP, boss.hp + event.get("amount", 1))
    if has_boss():
        sword_dot_logic.do_spawn()
    del_boss_fades=[]
    for i,fade in enumerate(boss_fades):
        alive=fade.update()
        if not alive:
            del_boss_fades.append(i)
        fade.draw(screen)
    for i in reversed(del_boss_fades):
        boss_fades.pop(i)
    del_bosses=[]
    for i,boss in enumerate(bosses):
        alive=boss.update()
        if not alive:
            del_bosses.append(i)
        boss.draw(screen)
    for i in reversed(del_bosses):
        bosses.pop(i)
    return
