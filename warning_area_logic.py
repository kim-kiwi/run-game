from utils import draw_rect, Vector


gameState=None
warning_areas=[]

SEC=60
class WarningArea:
    def __init__(self,pos,size,time=1*SEC):
        if time==0:
            raise ValueError("time cannot be zero")
        self.pos=pos
        self.size=size
        self.time=time
        self.init_time=time
    def update(self):
        self.time-=1
        if self.time<=0:
            return False
        return True
    def draw(self, screen):
        draw_rect(screen, *self.pos, *self.size, c=(255,0,0,255*(self.time/self.init_time)))

def init(gs):
    global gameState, warning_areas
    gameState=gs
    warning_areas=[]
def do_spawn(pos=Vector(0,0),size=(0,0),time=None):
    warning_areas.append(WarningArea(pos=pos,size=size,time=(time or 1*SEC)))
def do(screen):
    del_warning_area=[]
    for i,warning_area in enumerate(warning_areas):
        alive = warning_area.update()
        if not alive:
            del_warning_area.append(i)
        warning_area.draw(screen)
    for i in reversed(del_warning_area):
        warning_areas.pop(i)
