# Volleyball launch 도착지점 조정 방법

## 관련 코드 위치

배구공 발사 도착지점은 `volleyball_logic.py`의 `launch()`와 `hit_y()`가 결정한다.

```python
def launch(self):
    self.phase = "flight"
    self.tick = 0
    target_y = self.hit_y()
    target = Vector(gameState.plr.pos.x, target_y)
    direction = target - self.pos
    length = max(1, math.hypot(direction.x, direction.y))
    self.vel = Vector(direction.x / length * FLIGHT_SPEED, direction.y / length * FLIGHT_SPEED)

def hit_y(self):
    return 735 if self.dodge == DODGE_JUMP else 600
```

## 현재 도착지점 계산 방식

1. `launch()`가 실행되는 순간의 플레이어 x 좌표를 목표 x로 사용한다.
2. `hit_y()`가 회피 타입별 목표 y 좌표를 반환한다.
3. `target = Vector(gameState.plr.pos.x, target_y)`가 최종 목표 좌표다.
4. 현재 배구공 위치에서 목표 좌표까지의 방향 벡터를 구한다.
5. 방향 벡터를 정규화한 뒤 `FLIGHT_SPEED`를 곱해 초기 속도를 만든다.
6. 발사 이후에는 매 프레임 `GRAVITY`가 y 속도에 더해져 포물선이 된다.

따라서 실제 공의 경로는 `target`을 정확히 직선으로 통과하는 보장이 없다. `launch()`는 초기 방향만 정하고, 이후 중력 때문에 공은 점점 아래로 휘어진다.

## y 도착지점 조정

회피 난이도는 `hit_y()`의 반환값을 바꾸는 것이 가장 직접적이다.

```python
def hit_y(self):
    return 735 if self.dodge == DODGE_JUMP else 600
```

값을 키우면 공과 충돌 판정이 더 아래로 내려간다.

값을 줄이면 공과 충돌 판정이 더 위로 올라간다.

권장 기준:

- `DODGE_JUMP`: 플레이어가 점프로 피해야 하므로 낮은 위치가 적합하다. 예: `720` ~ `760`
- `DODGE_SLIDE`: 플레이어가 슬라이드로 피해야 하므로 높은 위치가 적합하다. 예: `580` ~ `640`

주의할 점:

- 플레이어 기준 바닥 y는 `player_logic.GROUND = 800`이다.
- 플레이어 서기 크기는 100x200이고 중심은 대략 y=700이다.
- 슬라이드 크기는 200x100이고 중심은 대략 y=750이다.
- 너무 낮게 잡으면 점프 경고인데도 슬라이드로 피할 수 있다.
- 너무 높게 잡으면 슬라이드 경고인데도 서 있어도 맞지 않을 수 있다.

## x 도착지점 조정

현재 목표 x는 발사 순간의 플레이어 위치다.

```python
target = Vector(gameState.plr.pos.x, target_y)
```

플레이어보다 앞쪽을 노리려면 x 오프셋을 더한다.

```python
target = Vector(gameState.plr.pos.x + 80, target_y)
```

플레이어보다 뒤쪽을 노리려면 x 오프셋을 뺀다.

```python
target = Vector(gameState.plr.pos.x - 80, target_y)
```

권장 기준:

- 공이 너무 빨리 플레이어 앞을 지나가면 `+50` ~ `+120`을 더한다.
- 공이 플레이어 뒤쪽으로 늦게 떨어지면 `-50` ~ `-120`을 뺀다.
- x 오프셋은 `FLIGHT_SPEED`, `GRAVITY`, 등장 위치에 영향을 받으므로 작은 값부터 조정한다.

## 중력과 속도 조정

도착지점만 바꿔도 충분하지 않으면 아래 상수를 조정한다.

```python
FLIGHT_SPEED = 34
GRAVITY = 1.15
```

`FLIGHT_SPEED` 효과:

- 값을 키우면 공이 더 빠르고 직선적으로 날아간다.
- 값을 줄이면 공이 더 느리고 중력 영향을 크게 받아 아래로 처진다.

`GRAVITY` 효과:

- 값을 키우면 공이 더 빨리 아래로 떨어진다.
- 값을 줄이면 공이 더 오래 떠 있고 직선에 가까워진다.

권장 조정 순서:

1. 먼저 `hit_y()` 값을 조정한다.
2. 다음으로 target x 오프셋을 조정한다.
3. 그래도 궤적이 어색하면 `FLIGHT_SPEED`를 2 단위로 조정한다.
4. 마지막으로 `GRAVITY`를 0.1 단위로 조정한다.

## 회피 타입별 예시

점프로 피하는 공을 조금 더 낮게 만들기:

```python
def hit_y(self):
    return 755 if self.dodge == DODGE_JUMP else 600
```

슬라이드로 피하는 공을 조금 더 높게 만들기:

```python
def hit_y(self):
    return 735 if self.dodge == DODGE_JUMP else 570
```

발사 목표를 플레이어보다 약간 앞쪽으로 잡기:

```python
target = Vector(gameState.plr.pos.x + 80, target_y)
```

## 디버깅 방법

1. 공 이미지 중심과 충돌 박스 중심이 같은지 확인한다.
2. `draw()`에서 임시 충돌 박스를 그려 실제 맞는 위치를 확인한다.
3. 튜닝이 끝나면 `print()`와 디버그 사각형은 제거한다.
4. `should_collide()`가 항상 `True`면 화면 어디서든 충돌할 수 있으므로 최종 구현에서는 비행 중이고 바운드 전일 때만 충돌하도록 제한한다.

권장 최종 형태:

```python
def should_collide(self):
    if self.phase != "flight" or self.bounced:
        return False
    return 150 < self.pos.x < 450
```

## 체크리스트

1. `JUMP!`는 실제로 점프해야만 피할 수 있는가?
2. `SLIDE!`는 실제로 슬라이드해야만 피할 수 있는가?
3. 공이 바닥에 닿은 뒤 다시 데미지를 주지 않는가?
4. 디버그 출력과 디버그 사각형을 제거했는가?
5. `python -m py_compile volleyball_logic.py`가 통과하는가?
