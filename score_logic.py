gameState = None
score_buffer = 0.0

TIME_SCORE_PER_SECOND = 100
FPS = 60


def init(gs):
    global gameState, score_buffer
    gameState = gs
    score_buffer = 0.0


def do():
    global score_buffer
    if not gameState:
        return

    score_buffer += TIME_SCORE_PER_SECOND / FPS
    add_score = int(score_buffer)
    if add_score > 0:
        gameState.score += add_score
        score_buffer -= add_score
