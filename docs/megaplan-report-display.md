# Megaplan: 가격의 문법 — 보기 설정(모드·테마·글꼴·크기)

> Generated 2026-09-24. Scope: `~/git-blog`의 `index.html` 셸(`<head>`/`<style>`/`<aside>`/`<script>`)과 `chapters/notes.html`의 인라인 스타일. 챕터 콘텐츠·이미지 파일은 변경하지 않는다.

---

## 1. Current-State Summary

### A. 색상 구조

- `:root`에 이미 17개 CSS 변수: `--paper --paper-2 --ink --ink-soft --rule --pine --pine-deep --bull --bear --gold --sidebar --sidebar-text --chip --shadow --sans --serif --measure`.
- 변수 밖 하드코딩(전수 조사, 콘텐츠 영역 9종): `th #ebe3d4`, `.note #e7eee8`, `.warn #f4e7e4`, `.atlas svg`/`figure.fig img` `#f7f1e6`, `.memo #efe8da`, `textarea #fffdf8`, 메타 텍스트 `#8a7f70`(3곳), `body::before` 격자 `rgba(27,24,20,.035)`, pine 위 텍스트 `#f3eee4`(`.skip`, notes.html 저장 버튼).
- 테마 무관 상수: 사이드바 크롬(`#161412 #241f1b #3a342d #8d8374 #7d7467 #d7b56a #d9d0c2` 등)과 `.hero-visual` 패널은 모든 테마에서 동일하게 유지 — 변수화 대상 아님.
- 챕터 파셜의 인라인 색상은 `chapters/notes.html` 4곳뿐. 나머지는 `var()`이거나 SVG 도장 색이다.

### B. 글꼴 구조

- 로드: `IBM Plex Sans KR(400;500;600)` + `Noto Serif KR(400;600;700)` Google Fonts 1회 요청.
- 본문 `.page` = `--serif` 17px/1.8, 패널/UI = `--sans`. `--serif`를 remap하면 제목(h2/h3/brand)까지 일관 전환된다.
- 본문 크기는 `.page { font-size: 17px }` 한 곳이 기준. `.lede`는 19px 고정이라 크기 프리셋에서 함께 조정.

### C. 이미지

- `images/`의 SVG 73개 + 인라인 SVG가 모두 `<rect fill="#f7f1e6">`로 자체 종이 배경을 칠한다 → 다크 모드에서도 '종이 카드'로 그대로 읽힌다. 이미지 재작업 불필요.

### D. 저장 규약

- `chart-grammar-*` localStorage 키 + `saveKey()`/try-catch 로더 패턴 확립됨.

---

## 2. 설계 결정

| 항목 | 결정 | 근거 |
|---|---|---|
| 모드 | 라이트 / 다크(먹) / 자동(기본, `prefers-color-scheme`) | 부트 스크립트·`applyDisp`가 모드+`matchMedia`를 해석해 `<html data-dark>`를 토글. 먹 팔레트는 `html[data-dark]` 한 블록 — 복제 없음, `matchMedia` change 리스너로 OS 전환 추종 |
| 테마 | 지류(현재) / 백지 / 세피아 — 라이트 배경 3종. 다크는 먹 단일 | `html[data-theme]` 오버라이드. 다크 블록을 뒤에 두어 theme과 무관하게 승리 |
| 글꼴 | 명조 Noto Serif KR(기본) / 나눔명조 / 고운 바탕 / 고딕 IBM Plex Sans KR | 가독성 검증된 Google Fonts 한글. 마루부리는 GF 미등록이라 제외. `--serif` 하나만 remap |
| 크기 | 작게 16 / 보통 17 / 크게 19px (`.page` 기준, `.lede` 연동) | 줄 길이 `--measure` 고정으로 ~40자/줄 유지 |
| UI | 사이드바 하단 `.progress-wrap` 아래 '보기' 세그먼트 버튼 | 책/아카이브 톤, 플로팅 요소 없음. 모바일은 '목차' 버튼 경유 |
| 그림 | 모든 테마에서 종이 카드 유지, 다크에서는 `filter: brightness(0.92)`로 눈부심만 눌림 | SVG가 자체 배경 보유 — 수정 0건 |
| 저장 | `chart-grammar-display` = `{m,t,f,s}` | 기존 키 규약 재사용 |
| FOUC | `<head>` 동기 부트 스크립트로 `<html>` dataset 확정 | 첫 페인트 전 적용 |
| 인쇄 | `@media print`에 팔레트 리셋 | 다크 상태 인쇄 시 흰 글자 방지 |

## 3. 팔레트

| var | paper | white | sepia | dark 먹 |
|---|---|---|---|---|
| --paper | #f3eee4 | #ffffff | #eadfc9 | #161310 |
| --paper-2 | #faf6ee | #f6f6f3 | #f3ead8 | #1f1b15 |
| --ink | #1b1814 | #191917 | #241c11 | #e9e1cf |
| --ink-soft | #4a453c | #4c4c48 | #5c4d38 | #b5a98f |
| --rule | #ddd3c3 | #e3e3dc | #d6c6a8 | #39322a |
| --pine | #2c5a4c | ← | ← | #5fae93 |
| --pine-deep | #1d3d34 | ← | ← | #8cc9b2 |
| --bear | #8f3d3a | ← | ← | #d18477 |
| --gold | #b08948 | #a07c3e | #9a7434 | #cfa75e |
| --chip | #ece4d6 | #eeeeea | #e3d5ba | #2b2620 |
| --shadow | .08 잉크 | .07 잉크 | .09 잉크 | .40 블랙 |
| --th-bg | #ebe3d4 | #efefe9 | #e4d6bb | #262119 |
| --note-bg | #e7eee8 | #e9f0ea | #e3ead6 | #1c2923 |
| --warn-bg | #f4e7e4 | #f6e9e6 | #efdfd4 | #2c1d1a |
| --memo-bg | #efe8da | #f0ece2 | #e7dcc2 | #25201a |
| --input-bg | #fffdf8 | #ffffff | #f8f1e0 | #1b1712 |
| --faint | #8a7f70 | #857c6c | #8f8065 | #8d8171 |
| --grid | .035 잉크 | .03 잉크 | .04 잉크 | .045 종이 |
| --plate | #f7f1e6 | ← 고정 | ← | ← |
| --on-pine | #f3eee4 | #f5f2ea | #f5f0e2 | #122019 |

## 4. 해결된 리스크 / 남은 고려사항

- ~~system용 media query 팔레트 복제~~ → `data-dark` 해석 속성으로 단일 블록화. 대신 JS 부트 스크립트 의존(사이트 자체가 JS 필수라 실해 없음).
- ~~선택 글꼴 2패밀리 css 규칙 비용~~ → 초기 렌더블로킹 css2는 기존 2패밀리(467KB)로 유지, 나눔명조·고운바탕(235KB)은 선택 시에만 `#extraFonts` 링크로 지연 삽입(woff2도 실사용 subset만).
- 다크 그림은 종이 카드 유지 + `brightness(0.92)` 감쇠. 다크 재색 SVG는 여전히 별도 웨이브.
- 고딕 선택 시 제목도 고딕으로 바뀐다(의도).

---

## 5. 실행 결과 — 다크 재색 SVG 웨이브 (2026-09-24)

- **방식**: `images/{pid}/{name}.dark.svg` 변형 73개를 `scripts/make_dark.py`가 생성(순수 hex 치환). `applyDisp`가 `data-dark` 해석 후 `swapFigs(dark)`로 `.page img`의 src를 `.svg`↔`.dark.svg` 스왑. 인라인 SVG(atlas 8·hero 1)는 src 스왑이 불가라 `--svg-*`/`--hero-*` CSS 변수로 재색.
- **도판 배경**: 기본 SVG 72개의 full-bleed `<rect fill="#f7f1e6">` 캔버스를 제거해 배경을 `--plate`로 이전. `--plate`가 테마를 따라간다 — 지류 `#f7f1e6`·백지 `#f6f6f3`·세피아 `#f3ead8`·먹 `#161310`(페이지 동화). 다크 변형은 `#161310` 캔버스를 다시 칠해 인쇄 폴백을 확보.
- **인쇄**: `beforeprint`에서 라이트 스왑, `afterprint`에서 복원. print 팔레트 리셋에 `--plate`+`--svg-*`+`--hero-*` 추가.
- **동기화 규약**: `build.py --check`가 `.dark.svg` 누락·스테일·잔여 캔버스 rect를 경고. STYLE_GUIDE §4에 재생성 규약 기재.
- **래스터 예외**: `theories/ichimoku.png`는 재색 불가 — `img[src$=".png"]`에 기존 `brightness(.92)`만 유지.
- **검증**: `make_dark.py --check`·`build.py --check` 0/0. Playwright — 라이트 픽셀 동일(plate=지류), 다크 스왑+페이지 동화, 백지/세피아 plate 추종, atlas/hero 재색, beforeprint/afterprint 스왑, printToPDF에서 라이트 도판, JS 오류 0. 기존 test_display 회귀 통과.
