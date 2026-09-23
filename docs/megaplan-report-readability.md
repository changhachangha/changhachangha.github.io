# Megaplan: 가격의 문법 — 가독성(타이포그래피) 개선

> Generated 2026-09-23. Scope: `~/git-blog`의 `index.html` 쉘 `<style>` 블록과 `<head>` 폰트 로드.
> 챕터 콘텐츠(`chapters/*.html`)는 변경하지 않는다 — 단락 길이가 이미 양호(평균 120~220자, 최대 480자)해서 문제는 조판이다.

---

## 1. Current-State Summary

### A. 본문 타이포그래피 측정치

| 항목 | 현재 값 | 책/장문 독서 기준 | 판정 |
|---|---|---|---|
| 줄 길이(measure) | `main` 980px − 패딩 112px = 최대 ~868px → 한글 **54~60자/줄** | 한글 30~45자/줄 | ❌ 최대 결함 |
| 본문 서체 | IBM Plex Sans KR(고딕) | 핸드북/책 정체성은 명조 계열 | ⚠️ 정체성 어긋남 |
| 본문 크기/행간 | 16px / 1.75 | 16~17px / 1.7~1.85 | ⚠️ 행간 무난, 서체와 함께 조정 |
| 문단 간격 | `p` 14px 단일값, 스케일 없음 | em 기반 리듬(0.9~1.2em) | ⚠️ 평탄 |
| 섹션 간격 | `h3` 상단 36px | 5~7개 섹션 구분은 2.4em 이상이 명확 | ⚠️ 약함 |
| `sup` 각주 | 기본 line-height | 각주 번호가 든 줄의 행간이 밀림 | ❌ 조판 결함 |
| 줄바꿈 | 기본(음절 분리) | 제목은 `keep-all`+`balance`, 본문은 음절 분리 유지 | ⚠️ 제목 개선 여지 |
| 명조 웨이트 | 600;700만 로드 | 본문 400 부재 | ❌ 선결 조건 |

### B. 구조적 안전성

- `build.py`는 `<!-- PAGE:id -->` 구역과 `// LEXICON` 블록만 재생성한다. `<style>`·`<head>`·`<script>`는 쉘 소유 — **CSS 수정은 재빌드 후에도 보존되고 `--check`의 `built != src` 경고도 발생하지 않는다.**
- `.page` 안의 실제 요소 목록(22개 파셜 전수 조사): `p`(416) `li`(482) `h3`(127) `h4`(17 — 전부 `.card` 안) `figure.fig`(85) `table`(13) `.card` `.atlas` `.chapter-toc` `.chapter-summary` `.note`/`.warn` `.footnotes` `.sources` `.check` `.pager` `.lex-*` `textarea`. `blockquote`/`dl` 없음.
- `#memoDock`은 `.page` 밖 `<main>` 직계 → 본문 명조 전환의 영향 밖.

---

## 2. 변경 항목 (Wave 1 — `index.html` 단일 파일)

| # | 항목 | 변경 | 근거 |
|---|---|---|---|
| T1 | 폰트 로드 | Noto Serif KR에 `400` 추가(`400;600;700`) | 명조 본문의 선결 조건. unicode-range 분할로 실사용 글리프만 다운로드 |
| T2 | 토큰 | `--sans` `--serif` `--measure: 44rem`(704px) | 17px 명조 기준 ~40자/줄 |
| T3 | 본문 명조 | `.page`를 serif 17px/1.8로 | 책 정체성 + 장문 가독성 |
| T4 | 고딕 되돌림 | `.page` 안 패널/UI(`.card` `.chapter-toc` `table` `.atlas` `.tag` `.pager` `.check` `.lex-*` `.note-list` `figcaption` `.crumb` `button/input/textarea`)에 sans 복원 | 패널=고딕, 흐름 텍스트=명조 규칙. `.note`/`.warn`/`.chapter-summary`/각주·출처는 산문이라 명조 유지 |
| T5 | 문단 간격 | `p` margin-bottom 14px→`1em`(17px), `ul/ol`→`1.25em`, `li+li` 상단 `0.4em` | 문단 사이 숨 쉴 곳 |
| T6 | 섹션 리듬 | `h3` margin `36/12`→`2.6em/0.8em`(≈62/19px), `h4`→`1.4em/0.5em`, `figure.fig`→`2em 0`, `.chapter-toc`→`2em`, `.footnotes/.sources`→`2.6em` | 챕터 안 계층 구분 명확화 |
| T7 | 조판 디테일 | `sup.fnref/.cit { line-height:0 }`, 제목 `text-wrap:balance`+`word-break:keep-all`, 본문 `text-wrap:pretty`, `.page a { text-underline-offset:.15em }`, `hanging-punctuation:first` | 각주 행간 들뜸 제거 + 점진적 향상(미지원 무시) |
| T8 | 모바일/인쇄 | 모바일 `.page` 16px, 인쇄 `orphans/widows:3` | 작은 화면·판형 대응 |

### 제외 판단

- **본문 `word-break:keep-all`**: 좁은 컬럼에서 오른쪽 여백이 들쭉날쭉해지는 부작용이 커 제목에만 적용. 본문은 한국어 조판 표준인 음절 분리 유지.
- **양끝 정렬(`text-align:justify`)**: 한글 웹에서 어중간한 자간을 만들어 가독성을 해침 — 왼쪽 정렬 유지.
- **콘텐츠 재구성**: 단락 길이가 이미 양호 — 이번 범위 밖.
- **다크모드/SSG**: 이전 보고서(D8/D9)에서 보류 판정 유지.

---

## 3. 리스크

1. **줄 길이 축소 부작용**: `.grid.three` 카드가 ~220px/열, `.atlas`는 minmax(220px) 기준 3열 유지, hero도 704px에서 성립 → Playwright로 시각 확인.
2. **폰트 페이로드**: 명조 400 추가분은 unicode-range로 사용 글리프만 로드, `display=swap` 유지.
3. **명조/고딕 경계**: 오버라이드 목록에서 빠진 요소가 있으면 의도치 않게 명조가 됨 → 전수 조사 목록(§1-B)으로 커버하고 렌더 확인.
4. **GitNexus**: `h5plain` 인덱스 루트가 `~`이고 HTML 인라인 `<style>`/`<script>`는 심볼 추출 대상이 아니라 `impact`/`detect_changes` 미적용(이전 세션과 동일 사유).

---

## 4. 검증

- `python3 scripts/build.py --check` → errors 0 / warnings 0 (CSS만 변경, `built == src` 유지)
- Playwright: 데스크톱(명조 본문·줄 길이·고딕 패널·sup 행간), 모바일 375px, 인쇄 PDF
- JS 콘솔 오류 0, Noto Serif KR 400 네트워크 로드 확인

## 5. 실행 결과 (완료)

- **T1~T8 전량 반영**: `index.html` 한 파일만 수정. 폰트 URL에 Noto Serif KR 400 추가, `--sans/--serif/--measure` 토큰 도입, `.page`를 명조 17px/1.8·`max-width:44rem`으로 전환하고 패널/UI는 고딕 복원, 문단·섹션 간격을 em 기반 리듬으로 정비, `sup` line-height 0·제목 balance/keep-all·본문 pretty·밑줄 오프셋 적용.
- **부가 수정(기존 결함)**: 모바일에서 `main`이 min-content(~490px)만큼 늘어나 375px 뷰포트를 넘어 가로 스크롤이 생기던 문제 — 그리드 아이템 `min-width:auto`가 원인. `main { min-width: 0 }`으로 해소(변경 전 빌드에서 동일 증상 확인 → 이번 변경의 회귀가 아님을 검증).
- **검증**: `build.py --check` 0/0. Playwright — 데스크톱 본문 17px 명조·704px 컬럼(~40자/줄), 카드·TOC·색인 고딕 유지, `sup` line-height 0 확인, h3 상단 62px. 모바일 375px에서 main/scrollWidth = 375/375(오버플로 제거), 본문 16px. A4 PDF 정상, JS 오류 0.
- **문서**: STYLE_GUIDE §1에 타이포 소유 규칙 추가(본문 명조/패널 고딕은 쉘이 소유, 챕터 파일에 폰트 스타일 금지).
