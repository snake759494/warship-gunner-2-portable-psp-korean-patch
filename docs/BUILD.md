# 빌드 방법

필요한 것: Python 3, Pillow, NumPy, pycdlib. 에뮬레이터 확인용으로 websocket-client.

1. 저장소 루트에 원본 ISO `Warship Gunner 2 Portable (Japan).iso` 를 둡니다.
2. ISO를 풀고 아카이브를 해제합니다. `python tools/extract_iso.py` → `work/iso`, `python tools/extract.py` → `work/unp/<아카이브>/NNNN.lz`, 원문 `translation/*_ja.json`
3. 복호화한 실행 파일을 `work/eboot_plain.bin` 에 둡니다.
4. 번역 대본을 `translation/batches/*.json`(원문)과 `*_ko.json`(`{"id": "번역문"}`)으로 둡니다. (대본은 저장소에 포함하지 않습니다.)
5. 저장소 루트에 `NanumSquareNeo-bRg.ttf`, `NanumSquareNeo-cBd.ttf`, `NanumSquareNeo-eHv.ttf` 를, `tools/fonts/` 에 `Galmuri7.ttf`·`Galmuri9.ttf` 를 둡니다.
6. 빌드합니다. `python tools/build.py` → `Warship Gunner 2 Portable (Korean).iso`
7. `python tools/check.py` 로 번역문 검사를 하고, xdelta를 만듭니다.
   `xdelta3 -e -0 -S none -s "원본.iso" "Korean.iso" WarshipGunner2Portable_KR.xdelta`

`tools/emu.py`·`tools/ppsspp_rpc.py` 는 PPSSPP 디버거(WebSocket)로 에뮬레이터를 조작하고 화면을 캡처하는 도구입니다.
