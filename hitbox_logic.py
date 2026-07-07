from utils import Vector


gameState=None
hitboxes=[]

SEC=60
class Hitbox:
    def __init__(self,pos,size,time=1*SEC,trigger=None):
        if time==0:
            raise ValueError("time cannot be zero")
        self.pos=pos
        self.size=size
        self.time=time
        self.init_time=time
        self.trigger=trigger or (lambda:0)
    def update(self):
        self.time-=1
        if self.time<=0:
            return False
        if gameState.plr and gameState.plr.check_collide(
            *self.pos, *self.size
        ):
            self.trigger()
        return True

def init(gs):
    global gameState, hitboxes
    gameState=gs
    hitboxes=[]
def do_spawn(pos=Vector(0,0),size=(0,0),time=None,trigger=None):
    hitboxes.append(Hitbox(pos=pos,size=size,time=(time or 1*SEC),trigger=trigger))
def do(screen):
    del_hitbox=[]
    for i,hitbox in enumerate(hitboxes):
        alive = hitbox.update()
        if not alive:
            del_hitbox.append(i)
    for i in reversed(del_hitbox):
        hitboxes.pop(i)
