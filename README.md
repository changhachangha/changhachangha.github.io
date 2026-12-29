# changhachangha.github.io
가격의 문법 · 차트 기술적 분석 지식 창고

## 작업 흐름
1. `make setup` — 새 워크트리 준비 (python3만 필요)
2. 작업 — 챕터는 `chapters/*.html`에서 고치고 `python3 scripts/build.py`로 반영 (`docs/STYLE_GUIDE.md`)
3. `make verify` — 문법·`build.py --check`·`make_dark.py --check`·도구 테스트(`scripts/dev/tests`), 실패하거나 `index.html`이 `chapters/`보다 낡았으면 0이 아닌 종료코드
4. PR → 머지 뒤 `make health`로 배포 사이트 확인
   - 접속 불가는 기본으로 `no running target`/exit 0, `make health HEALTH_REQUIRE=1`(또는 `HEALTH_URL=<주소>` 명시)이면 `health: FAIL … (required)`/exit 1
