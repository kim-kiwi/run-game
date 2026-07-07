def linear(t):
    return t


def ease_out_cubic(t):
    return 1.0 - (1.0 - t) ** 3


def ease_out_back(t, overshoot=5):
    t -= 1.0
    return 1.0 + (t * t * ((overshoot + 1.0) * t + overshoot))

def _set_value(target, attr_name, value):
    if isinstance(target, list):
        target[attr_name]=value
        return
    if isinstance(target, (dict, object)):
        setattr(target, attr_name, value)
        return
    raise ValueError("unexpected target type:", type(target))

def _get_value(target, attr_name):
    if isinstance(target, list):
        return target[attr_name]
    if isinstance(target, (dict, object)):
        return getattr(target, attr_name)
    raise ValueError("unexpected target type:", type(target))

class Tween:
    def __init__(self, target, attr_name, start, end, duration, ease=linear, formatter=None):
        self.formatter=formatter
        self.target = target
        self.attr_name = attr_name
        self.steps = []
        self.index = 0
        self.value = float(start)
        self.finished = False
        self.paused = False
        self.add_step(start, end, duration, ease)
        _set_value(self.target, self.attr_name, self.formatter(self.value) if self.formatter else self.value)

    def add_step(self, start, end, duration, ease=linear):
        self.steps.append(
            {
                "start": float(start),
                "end": float(end),
                "duration": max(1, int(duration)),
                "ease": ease,
                "tick": 0,
            }
        )
        return self

    def _current(self):
        if self.index >= len(self.steps):
            return None
        return self.steps[self.index]

    def step(self, delta=1):
        if self.finished or self.paused:
            return self.value

        current = self._current()
        if current is None:
            self.finished = True
            return self.value

        current["tick"] += delta
        progress = min(1.0, current["tick"] / current["duration"])
        self.value = current["start"] + (current["end"] - current["start"]) * current["ease"](progress)
        _set_value(self.target, self.attr_name, self.formatter(self.value) if self.formatter else self.value)

        if current["tick"] >= current["duration"]:
            self.value = current["end"]
            _set_value(self.target, self.attr_name, self.formatter(self.value) if self.formatter else self.value)
            self.index += 1
            if self.index >= len(self.steps):
                self.finished = True
            else:
                next_step = self.steps[self.index]
                next_step["start"] = self.value

        return self.value

    def done(self):
        return self.finished

    def pause(self):
        self.paused = True
        return self

    def resume(self):
        self.paused = False
        return self
