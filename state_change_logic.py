import ev

gameState = None


def init(gs):
    global gameState
    gameState = gs


def do():
    if not gameState:
        return
    for event in ev.poll(ev.STATE_CHANGE):
        target_state = event.get("state")
        if isinstance(target_state, int):
            gameState.state = target_state
    for event in ev.poll(ev.BOSS_LOST):
        gameState.state = 7
