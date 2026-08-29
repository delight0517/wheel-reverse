# WheelReverse 🖱️⬆️⬇️

**윈도우에서 마우스 휠 방향을 전역으로 즉시 반전하는 가벼운 트레이 유틸**  
_A lightweight Windows tray utility that globally reverses your mouse wheel direction instantly._

윈도우 기본 설정(레지스트리 `FlipFlopWheel`)으로는 휠 반전이 안 되거나
재부팅이 필요합니다. WheelReverse는 검증된 저수준 훅(`WH_MOUSE`)으로
휠 델타 부호를 실시간 반전시켜 **관리자 권한 없이, 재부팅 없이** 바로 적용됩니다.

> macOS의 "자연스러운 스크롤(Natural Scrolling)"처럼 쓰고 싶은 분,
> 마우스만 뒤집고 싶은 분, 트랙패드/원격 데스크톱과 방향을 맞추고 싶은 분께.

- ✅ 관리자 권한 불필요 — 일반 사용자로 실행
- ✅ 재부팅 불필요 — 즉시 적용
- ✅ 전역 적용 — 모든 프로그램에서 동작
- ✅ 시작프로그램 등록 — 부팅부터 자동 실행

---

## ✨ 만든 사람 (Developer)

**로간 (GeunHu Kim) — "박새로이(Baksaeroyi)" 페르소나로 활동하는 자동화 엔지니어**

> "내가 안 해도 되게 만들자." — 반복되는 수동 작업은 자동화로 끝내는 걸 지향합니다.
> 누구나 클릭 한 번(또는 아예 부팅부터)으로 휠 반전을 켜고 잊을 수 있게 만든 유틸입니다.

| | |
|---|---|
| 🏠 GitHub | https://github.com/delight0517 |
| 📦 이 저장소 | https://github.com/delight0517/wheel-reverse |
| 🧠 포트폴리오 | https://delight0517.github.io/releasepilot-reports/links/ |
| ✉️ 문의 | rogan2534@gmail.com |

- macOS·Windows·iOS·Android 전 플랫폼 앱 출시 자동화
- 반복 작업 자동화, API 통합, AI 에이전트 운영
- **원격·단기 외주 환영** (풀스택 웹/앱, Python, AI API 연동)

---

## 🚀 사용법 (가장 쉬운 방법)

1. [Releases](https://github.com/delight0517/wheel-reverse/releases)에서 `WheelReverse.exe`를 다운로드합니다.
2. 아무 폴더에 둔 뒤 `WheelReverse.exe` 더블클릭 → 트레이(알림 영역)에 아이콘이 나타나고 **즉시 반전 시작**.
3. 트레이 아이콘:
   - **좌클릭** → 반전 켜기/끄기 토글
   - **우클릭** → 메뉴
     - `휠 반전 켜기/끄기`
     - `시작프로그램 등록` → 로그인 시 자동 실행
     - `시작프로그램 해제`
     - `종료`

> 명령줄: `WheelReverse.exe --install` (시작프로그램 등록 + 실행),
> `WheelReverse.exe --debug` (동작 기록을 `debug.log`에 남김).

---

## 🔧 소스로 직접 실행 / 빌드

```bash
# 의존성: pywin32 (트레이용) — 순수 ctypes 빌드본은 불필요
pip install pyinstaller

# 소스 실행
python wheel_reverse.py

# 단일 EXE 빌드
pyinstaller --onefile --noconsole --name WheelReverse --add-binary "scroll_hook.dll;." wheel_reverse.py
```

`scroll_hook.dll`은 반드시 `WheelReverse.exe`와 **같은 폴더**에 있어야 합니다.

---

## 🧠 동작 원리

- `scroll_hook.dll`이 `SetWindowsHookEx(WH_MOUSE, ...)` 전역 훅을 겁니다.
- 모든 프로세스에 dll이 주입되고, 휠 이벤트(`WM_MOUSEWHEEL`)의 `mouseData` 델타
  부호를 뒤집어 시스템 전체에 전달합니다.
- `wheel_reverse.py`(또는 빌드본)는 dll을 로드/언로드하고 트레이 UI·시작프로그램을 관리합니다.

---

## 📜 라이선스 / 크레딧

MIT License. 내부 훅 엔진 `scroll_hook.dll`은
[`natural-scroll-windows`](https://github.com/themanlee7942/natural-scroll-windows)
(themanlee7942, MIT)를 재사용했습니다. 원저자에게 감사드립니다.
