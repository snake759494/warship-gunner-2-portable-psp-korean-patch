# 워십거너 2 포터블 (PSP) 비공식 한글패치

<p align="center"><img src="docs/images/01_title.png" width="480" alt="타이틀"></p>

PSP 일본판 **ウォーシップガンナー2 ポータブル (WARSHIP GUNNER 2 PORTABLE, ULJM-05553)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

## 적용 방법

1. 아래 해시와 일치하는 **원본 `.iso`** 를 준비합니다. (CSO·CHD 등으로 변환한 이미지에는 적용할 수 없습니다.)
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Warship Gunner 2 Portable (Japan).iso'`
2. xdeltaUI 같은 도구로 원본 `.iso` 에 `WarshipGunner2Portable_KR_v1.1.xdelta` 를 적용합니다. (Patch = xdelta, Source File = 원본 ISO, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "Warship Gunner 2 Portable (Japan).iso" WarshipGunner2Portable_KR_v1.1.xdelta "Warship Gunner 2 Portable (Korean).iso"`
3. 만들어진 ISO를 PPSSPP 또는 커스텀 펌웨어(PSP·PS Vita Adrenaline 등)에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ISO 크기 | 894,828,544 바이트 |
| 원본 ISO MD5 | `2948f4218314e9161114ddc88ae7c9e2` |
| 원본 ISO SHA-256 | `65cc9d202d4ef5802792702726c7dc6a91e788f2a18746700cbd14eb42d60c4d` |
| xdelta SHA-256 | `cc78551c3376c572fe5a663ae13ddd2c3719cb75b8f52036ae2fc1fb4ab622da` |
| 결과 ISO 크기 | 894,828,544 바이트 |
| 결과 ISO MD5 | `7bc922005afcd943f4a1fb630a6eaf26` |
| 결과 ISO SHA-256 | `ce919e065f962edcc808bdbeaacde94bfe2b44643b4602d6794271f0597e2051` |

## 주의
- 일본판(ULJM-05553) 원본 전용입니다.
- ISO 크기는 원본과 같습니다. 실행 파일(EBOOT.BIN)은 복호화한 평문 실행 파일로 바뀝니다.
- 오프닝 동영상과 회사 로고 동영상에는 대사·나레이션·일본어 글자가 없어(음악만 나옴) 자막을 넣을 곳이 없습니다.
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 일반 세이브 데이터는 그대로 쓸 수 있습니다.
- xdelta는 2차 압축을 쓰지 않은 형식입니다(약 1.9MB).

## 한글화 내용
- 시나리오 대사·브리핑·메뉴·함선/무장/부품 이름과 설명·튜토리얼·도감·시스템 메시지 등 **문자열 약 1만 2천 개(약 29만 자) 전체 직접 번역** (기계 번역 사용하지 않음)
- 실행 파일 안의 메뉴·시스템 문자열도 같은 바이트 길이 안에서 번역
- 게임 글꼴에 한글 2,401자 추가 (나눔스퀘어네오 Regular, 쓰지 않는 한자 코드 자리에 배치)
- 부대명 입력 화면에 한글 입력판 추가
- 타이틀 화면과 PSP 홈 화면(XMB) 로고 아래에 원본을 가리지 않도록 작은 한글 제목 「워십거너 2 포터블」을 자막처럼 넣음, 홈 화면 게임 이름(PARAM.SFO) 한글화
- 그림 글자 한글화 (원본 위치·크기 측정 맞춤)
  - 작전성공·작전실패·작전중지 결과 배너, 초병기전 표시, 미탑재·수중무장·자동무장 라벨, 빈 슬롯 「없음」
  - 전투 화면 조작 일람(옵션의 조작 설명 그림) 제목과 버튼 설명 12곳
  - 프롤로그 날짜 자막 2장면(「때는 1년을 거슬러 올라가――」, 「그리고 현재――」)
  - 아주 작은 글자는 갈무리7·9로: 브리핑 「결행시각」, 튜토리얼 설명 그림 4장(능력치·메뉴 이름)

## 그대로 둔 것
- 타이틀 로고 원본 그림(한글 제목은 아래에 따로 넣음), 회사 로고
- 동영상(대사·글자 없음)
- 일본어 음성
- 난이도 이름(VERY EASY 등)·FAR-C-060 같은 작전 코드처럼 원판부터 영어인 표기

## 검증 범위
PPSSPP에서 한글 제목을 넣은 타이틀·메인 메뉴·난이도 선택·오프닝 자막·1화 전투와 대사·작전 결과·세계 정세 해설·프롤로그 날짜 자막·부대명 입력·전술 튜토리얼 확인·작전 제목·함교 대사·브리핑·전투 HUD·일시정지 메뉴·환경설정·조작 일람을 실제로 확인했습니다. 텍스처는 디스크 안의 모든 그림을 꺼내 일본어가 있는 것을 전수 확인했습니다. 2화 이후 중후반 시나리오, 설계·개발 화면 전체, 멀티플레이, 실기 PSP는 직접 확인하지 못했습니다. 문제를 발견하면 Issues로 알려 주세요.

## 스크린샷
<p>
<img src="docs/images/02_main_menu.png" width="400"> <img src="docs/images/03_difficulty.png" width="400">
<img src="docs/images/04_opening_caption.png" width="400"> <img src="docs/images/05_battle.png" width="400">
<img src="docs/images/06_flashback_caption.png" width="400"> <img src="docs/images/07_name_entry.png" width="400">
<img src="docs/images/08_mission_title.png" width="400"> <img src="docs/images/09_dialogue.png" width="400">
<img src="docs/images/10_briefing.png" width="400"> <img src="docs/images/11_pause_menu.png" width="400">
<img src="docs/images/12_controls_chart.png" width="400">
</p>

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/TRANSLATION_GUIDE.md](docs/TRANSLATION_GUIDE.md) — 번역 지침
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
