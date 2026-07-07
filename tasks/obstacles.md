# 장애물 구현 계획

## 1. 공통 정리

1. 기존 `test_spike.py`, `book_spike.py`의 `init`, `do_spawn`, `do`, `get_active_ranges` API를 따른다.
2. 새 기능은 `*_logic.py` 파일로 분리한다.
3. 모든 문서와 소스는 UTF-8로 저장한다.
4. `stage_manager_logic.py`에서 새 모듈의 초기화, 스폰, 렌더링 호출을 연결한다.

## 2. 농구공 `basketball_logic.py`

1. `assets/images/basketball.png`를 로드한다.
2. 화면 오른쪽 밖에서 생성해 게임 속도보다 빠르게 왼쪽으로 이동시킨다.
3. 일정한 진폭의 사인 파형으로 위아래로 튀는 움직임을 만든다.
4. 충돌 박스는 서 있으면 맞고 슬라이드 상태면 피할 수 있는 높이에 둔다.
5. 충돌 시 `ev.PLR_DMG`를 발생시키고, 화면 왼쪽 밖으로 나가면 제거한다.

## 3. 경고문 `warning_logic.py`

1. 화면 중앙에 경고 텍스트를 표시하는 독립 모듈로 만든다.
2. `show(message, duration)` API로 배구공이 "JUMP!" 또는 "SLIDE!"를 요청한다.
3. `do(screen)`에서 남은 시간 동안 큰 글씨와 외곽선을 그린다.
4. `init(gameState)`에서 폰트와 상태를 초기화한다.

## 4. 배구공 `volleyball_logic.py`

1. `assets/images/volleyball.png`를 로드한다.
2. 등장 단계에서 `(1500, 1000)`에서 `(1000, -500)`까지 smoothstep 보간으로 이동한다.
3. 잠시 대기한 뒤 회피 타입을 `JUMP` 또는 `SLIDE` 중 선택하고 경고문을 표시한다.
4. 발사 단계에서 플레이어 쪽으로 날아가며, 회피 타입에 따라 충돌 박스 높이를 다르게 둔다.
5. 바닥에 닿으면 반사 속도로 한 번 이상 튕기며 화면 밖으로 퇴장한다.
6. 화면 밖으로 충분히 벗어나면 제거한다.
