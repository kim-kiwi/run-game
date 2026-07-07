events={}

PLR_DMG="player_damage"
PLR_HEAL="player_heal"
PLR_MODE_CHANGE="player_mode_change"
BOSS_DMG="boss_damage"
BOSS_HEAL="boss_heal"
STATE_CHANGE="state_change"
RESET="reset"
MOUSE_CLICK="mouse_click"
BOSS_LOST="boss_lost"

def emit(ev_type, data={}):
    global events
    if not ev_type in events:
        events[ev_type]=[]
    events[ev_type].append(data)

def poll(ev_type):
    if not ev_type in events:
        return []
    ev = events[ev_type]
    del events[ev_type]
    return ev

def peek(ev_type):
    if not ev_type in events:
        return []
    return events[ev_type]

def do():
    reset()

def reset():
    global events
    events={}
