# 김치/화분 장애물 구현 계획

## 김치 `kimchi_logic.py`

- [x] `assets/images/kimchi.png`를 로드한다.
- [x] 200x100 크기로 스케일한다.
- [x] 바닥 위에 놓인 긴 장애물로 화면 오른쪽 밖에서 생성한다.
- [x] 매 프레임 `gameState.speed`만큼 왼쪽으로 이동한다.
- [x] 플레이어와 충돌하면 `ev.PLR_DMG`를 발생시킨다.
- [x] 화면 밖으로 나가면 제거한다.
- [x] 기존 장애물 API(`init`, `do_spawn`, `do`, `get_active_ranges`)를 제공한다.

## 화분 `pot_logic.py`

- [x] `assets/images/pot.png`와 `assets/images/broken_pot.png`를 로드한다.
- [x] y=0에서 생성되어 중력으로 떨어지게 한다.
- [x] 바닥에 닿으면 착지 상태로 바꾸고 깨진 화분 이미지를 사용한다.
- [x] 낙하 중과 착지 후 모두 왼쪽으로 이동한다.
- [x] 플레이어와 충돌하면 `ev.PLR_DMG`를 발생시킨다.
- [x] 화면 밖으로 나가면 제거한다.
- [x] 기존 장애물 API(`init`, `do_spawn`, `do`, `get_active_ranges`)를 제공한다.

## 스테이지 연결

- [x] `stage_manager_logic.py`에서 두 모듈을 import한다.
- [x] `init()`에서 두 모듈을 초기화한다.
- [x] 인게임 스테이지에서 `do_spawn()`을 호출한다.
- [x] 매 프레임 `do(screen)`을 호출해 렌더링과 충돌 처리를 수행한다.
