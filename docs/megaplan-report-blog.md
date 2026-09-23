# Megaplan: 가격의 문법 — 개선 및 내용 추가

> Generated 2026-09-23. Scope: `~/git-blog` 전체 — `index.html` 셸, `chapters/*.html` 파셜 18개, `scripts/build.py`, `images/`, 배포(GitHub Pages).

---

## 1. Current-State Summary

### A. 콘텐츠 아키텍처

단일 `index.html` 해시 라우터 SPA. 본문 원본은 `chapters/chNN.html` 파셜이고, `scripts/build.py`가 `<!-- PAGE:id -->` 마커 구역과 `// LEXICON` 블록을 재생성한다. `index.html` 직접 편집 금지, 챕터 수정은 파셜에서만(STYLE_GUIDE §0).

| 파트 | 페이지(id) | 본문 길이 | 상태 |
|---|---|---|---|
| 시작 | home(00) · map(01) · assumptions(02) | 16.2KB·~6.0k자 / ~6.0k자 / ~6.0k자 | 완성 |
| 이론 | theories(03) · structure(04) · smc(05) | ~8.0k / ~6.7k / ~6.5k자 | 완성 |
| 읽는 법 | charts(06) · patterns(07) · candles(08) · atlas(09) | ~6.4k / ~7.0k / ~6.1k / ~5.4k자 | 완성 |
| 도구 | ratios(10) · harmonic(11) · indicators(12) · time(13) | ~7.3k / ~5.9k / ~7.9k / ~5.9k자 | 완성 |
| 축적 | relations(14) · extra(15) · lexicon(16) · notes(17) | ~6.8k / ~6.4k자 / 구조 / 구조 | 완성 |

- 챕터 규격: 요약·챕터TOC·h3 섹션 5~7개·figure.fig(캡션+출처)·용어 각주·출처 ≥3. `build.py --check` 현재 0 errors / 0 warnings.
- 용어 색인 138개(LEX 블록에서 자동 수집). 이미지 60개 전량 자체 제작 SVG — 외부 라이선스 리스크 없음.
- 지식 지도(ch01)가 7층 분류(시장이론/표현도구/구조/패턴/비율시간/지표/언어)를 세우고 각 층을 챕터에 연결한다.

### B. 셸 기능(`index.html` <script>, ~276행)

- 해시 라우터: `pages` 배열(18 id) + `titles` 맵 + `render()`가 `.page.show` 토글. `current()`는 `#id`만 인식 — `#id/sec`는 "home"으로 떨어진다.
- 검색창(`#q`): `searchIndex` = lexicon 138 + 페이지 제목 18. **본문(~10만자)은 검색 대상이 아님.** 상위 8건, 스니펫 없음.
- 색인 필터(`#lexFilter` + `[data-lex]` 분류 버튼), 챕터 TOC는 `data-scroll` 클릭 → `scrollIntoView`(URL에 기록 안 남음).
- localStorage: `chart-grammar-read`(열람 챕터 집합 → 진행 바), `chart-grammar-memos`(챕터별 메모), `chart-grammar-notes`(독립 노트).보내기 없음.
- 모바일: 980px 브레이크포인트에서 사이드바 슬라이드(`#menuBtn`). 인쇄 CSS 없음.

### C. 기술/배포

- GitHub Pages(`changhachangha.github.io`), `.nojekyll` 있음. CNAME 없음 → canonical은 `https://changhachangha.github.io/`.
- `<head>`: charset+viewport+title+Google Fonts 뿐. **meta description/OG/canonical/favicon 없음.** sitemap.xml/robots.txt/404.html 없음. JSON-LD 없음.
- CI 없음 — `build.py --check`는 로컬 수동 실행.
- `images/chNN/` 디렉터리도 챕터 번호 기반 — `chapters/chNN`과 같은 위치 결합.

---

## 2. Gap Analysis — 벤치마크 대비

### 벤치마크 커버리지 매트릭스

| 벤치마크 항목 | 출처 | 이 블로그의 상태 |
|---|---|---|
| 경매시장 이론·참여자 | tradingwyckoff M2 | ✅ map·extra(TPO 섹션) |
| 볼륨 프로파일 정의·구성요소(POC/VA/HVN/LVN) | tradingwyckoff M3 | ⚠️ indicators-5·extra-2에서 개요만. HVN/LVN 미정의 |
| 프로파일 유형(세션/고정범위/복합)·형상(D/P/b) | tradingwyckoff M4-5 | ❌ 없음 |
| 가치영역 원칙(레인지/지속/반전/실패한 반전)·VPOC 이동 | tradingwyckoff M6-8 | ❌ 없음 |
| Wyckoff 2.0 통합(구조+VWAP+프로파일) | tradingwyckoff M9 | ⚠️ 개념 언급만 |
| 자금관리·포지션 사이징·기대값 | ChartSchool Stage 1, BabyPips | ❌ 없음(R배수가 색인에만 존재) |
| 트레이딩 심리(틸트·복수매매·규칙 붕괴) | ChartSchool Stage 3 | ❌ 없음 |
| 루틴·체크리스트·스토킹·모니터링·청산·재검토 | ChartSchool Stage 5-10 | ❌ 없음 |
| 트레이딩 플랜·저널 | BabyPips | ⚠️ notes 기능은 있으나 방법론 없음 |
| 백테스트 위생 | — | ⚠️ extra-4 한 섹션(표본/다중검정 심화 여지) |
| 시장 폭(브레드스) 지표 | ChartSchool Market Indicators | ✅ time-3(A/D·McClellan·NH-NL) |
| 인터마켓 | Murphy/ChartSchool | ✅ time-6 |
| 갭·세션·오프닝 레인지 | ChartSchool | ✅ time-4·5 |
| 톱다운 분석(국면→구역→방아쇠) | ChartSchool/Murphy | ⚠️ time-1 멀티TF + relations-5에 골격만 |
| 시장별 제도 차이(KRX 동시호가/VI/공매도, 코인 펀딩/OI/24h) | — | ❌ 없음 |

### 핸드북 자체 문구와의 충돌

- ch00 면책: "백테스트 코드, 포지션 사이징, 심리 훈련은 다른 책의 몫이다" — **신규 챕터 추가 시 이 선언이 stale이 된다.** 문구 갱신 필요.
- ch01의 7층 분류는 "지식 객체"의 분류이지 실행(리스크·루틴)을 담는 층이 없다 → 실행 계층은 층 바깥의 "사용 영역"으로 위치를 명시해야 map이 stale해지지 않는다.

---

## 3. Bugs Found (실제 결함)

1. **`render()`의 `JSON.parse(readKey)` 무try** — `chart-grammar-read`가 깨지면 해시 이동 때마다 render가 throw해 앱 전체가 멈춘다. `loadMemos`/`loadNotes`는 try/catch인데 이것만 아님 (index.html:2677).
2. **`current()`가 `#id/sec` 미인식** — 섹션 해시를 붙이면 "home"으로 떨어진다. 같은 상태에서 메모를 쓰면 `memos["home"]`에 저장될 위험 (2663-2666, 2703).
3. **`data-scroll` 클릭이 URL을 갱신하지 않음** — 섹션 단위 공유 링크가 불가능 (2694-2699).
4. **검색이 색인+제목만 대상** — 본문 ~10만자는 도달 불가. 스니펫 없음, 8건 절삭 (2875-2883).
5. **build.py 위치 결합** — `pages[i] → ch{i:02d}.html`. 중간 삽입 시 뒤 파셜 전부 리네임. `images/chNN/`도 동일 결합 (build.py:50-56).
6. **홈 카드가 챕터 번호를 하드코드** — "16 · 사전"(lexicon), "17 · 축적"(notes). 챕터 추가로 번호가 밀리면 수동 갱신 필요 (ch00:37,49).
7. **SEO 전무** — description/OG/canonical/favicon/sitemap/robots/404 부재. 해시 라우터 특성상 챕터별 인덱싱은 구조상 불가(본문은 단일 문서 DOM에 있음).
8. **a11y 부족** — `#menuBtn`에 aria-expanded/controls 없음, 활성 nav 링크에 aria-current 없음, 스킵 링크 없음.
9. **`init()` dead path** — 일회성 마이그레이션 도구가 남아 있고 새 pid 매핑과 함께 갱신 필요(혹은 폐기 표기).
10. **인쇄 미대응** — `.page{display:none}` 구조라 인쇄 시 활성 챕터만 나오고 사이드바/메모가 섞인다.

---

## 4. Improvement Backlog (impact 순)

### Wave 0 — 구조 선행 (이번 세션)

| # | 항목 | Effort | Files | 수용 기준 |
|---|---|---|---|---|
| A1 | build.py를 페이지 id 기반 `chapters/{pid}.html` 매핑으로 전환 + 파셜 18개 `git mv` + `images/chNN`→`images/{pid}` + 챕터 파일 내 src 경로 갱신 + 헤더 주석 번호 갱신 | M | build.py, chapters/*, images/*, STYLE_GUIDE.md | 재빌드 결과 index.html 바이트 동일, --check 0/0 |
| A2 | STYLE_GUIDE §0/§7을 id 기반 규약으로 갱신 | S | docs/STYLE_GUIDE.md | 규약과 실제 파일명 일치 |

### Wave 1 — 콘텐츠 추가 (이번 세션)

| # | 항목 | Effort | Files | 수용 기준 |
|---|---|---|---|---|
| B1 | ch16 `profile` 볼륨 프로파일 — 수직/수평 거래량, POC·VA·HVN·LVN, 프로파일 유형, D/P/b 형상, 가치영역 원칙, VPOC 이동·Wyckoff 2.0, 한계 | L | chapters/profile.html, images/profile/(4-6 SVG) | 5-8k자, 필수 블록, 출처≥3(Steidlmayer·Dalton·Villahermosa) |
| B2 | ch17 `markets` 시장의 결 — KRX(동시호가·VI·공매도·수급), 코인(24h·펀딩·OI·청산), 선물/FX(만기·롤오버·세션), 데이터 출처 차이, 이식 한계 | L | chapters/markets.html, images/markets/ | 5-8k자, 사실 기재는 확인 가능한 공식 범위로 |
| B3 | ch18 `risk` 리스크와 자금관리 — 엣지와 생존, R배수·기대값, 포지션 사이징(고정비율·손절역산·켈리 비판), 손절 설계, 드로다운·연패 수학, 심리 | L | chapters/risk.html, images/risk/ | 5-8k자, 출처≥3(Elder·Van Tharp·Aronson) |
| B4 | ch19 `routine` 루틴과 복기 — 톱다운 순서, 체크리스트, 시나리오+무효화 문장화, 트레이드 저널(notes 연동), 복기 단위, 백테스트 위생 심화 | L | chapters/routine.html, images/routine/ | 5-8k자, 출처≥3(Aronson·Elder) |
| B5 | 연쇄 갱신: pages/titles/사이드바('실전' 그룹 신설, lexicon/notes→'참고' 그룹·20/21), home 구조표+카드 번호+면책 문구, map 실행 계층 단락, extra 상호 링크 | M | index.html, home.html, map.html, extra.html | --check 0/0, 링크 전부 유효 |
| B6 | 신규 챕터 korean-humanizer + korean-spell-check 패스 | M | 신규 4파일 | 대시·AI 상투어 0, 맞춤법 통과 |

### Wave 2 — 핵심 기능 (이번 세션)

| # | 항목 | Effort | Files | 수용 기준 |
|---|---|---|---|---|
| C1 | 본문 전문 검색: 첫 input에 lazy 인덱스(`.page`를 h3 단위로 절단 → {page,secId,title,text}), 결과를 '용어'/'본문' 두 그룹+스니펫, 클릭 시 `#page/sec` 이동 | M | index.html | 본문 용어로 섹션 히트, 기존 색인 검색 유지 |
| C2 | 섹션 딥링크 `#page/sec-id`: 해시 파싱 확장, 렌더 후 scrollIntoView, `data-scroll` 클릭 시 replaceState로 URL 기록, 기존 `#page` 호환 | M | index.html | `#risk/sec-risk-3` 직접 진입 시 해당 섹션 표시 |
| C3 | SEO 번들: meta description, canonical, OG 최소 세트, favicon.svg(신규), robots.txt, sitemap.xml(루트), 404.html→`/#home`, JSON-LD(WebSite) | S-M | index.html + 신규 4파일 | head에 메타 존재, 파일들 배포 루트에 위치 |
| C4 | 인쇄 CSS: 사이드바·메모·페이저 숨김, `.page` 전부 표시 | S | index.html | 인쇄 미리보기에서 전 챕터 순서대로 출력 |
| C5 | `render()`의 readKey 파싱 try/catch + `current()` 페이지/섹션 분리 파싱(B1·B2 수정) | S | index.html | 깨진 localStorage에서도 네비게이션 생존 |

### Wave 3 — 백로그

| # | 항목 | Effort | 메모 |
|---|---|---|---|
| D1 | ~~GitHub Action CI — push 시 `build.py --check`~~ **완료** | S | .github/workflows/check.yml |
| D2 | ~~스크롤스파이 — 읽는 섹션을 chapter-toc에 하이라이트~~ **완료** | S | IntersectionObserver + 스크롤 리스너, `a.here` 표시 |
| D3 | ~~용어 각주 호버 미리보기~~ **완료** | S-M | `#fnpop` 팝오버. fnref·cit 모두, 스크롤 시 앵커 추적·화면 이탈 시 숨김 |
| D4 | ~~노트/메모 export(JSON/MD 다운로드)~~ **완료** | S | 내 메모 페이지에 내보내기 카드 추가 |
| D5 | ~~읽기 진행률(스크롤 %)+이어 읽기 칩~~ **완료** | S-M | `chart-grammar-pos` 별도 키(readKey 무변경, 스펙과 차이 — 하위호환 우선) |
| D6 | ~~a11y 패스 — aria-current/expanded, 스킵 링크, focus-visible~~ **완료** | S | 스킵은 버튼(href 링크는 해시 라우터·체커와 충돌) |
| D7 | ~~`content-visibility: auto`로 대형 DOM 렌더 비용 절감~~ **완료** | S | figure.fig·.card·table에 적용, 인쇄 시 강제 해제 |
| D8 | 멀티페이지/SSG 전환 평가(Astro·Eleventy) — 챕터별 URL 인덱싱 | L | 구조 변경 커서 보류 판단 |
| D9 | 다크모드 | M | paper 톤이 정체성이라 우선순위 낮음 |
| D10 | ~~`init()` 폐기 또는 문서화~~ **완료** | S | build.py |

### 제외 판단

- **외부 이미지 도입**: 60개 전량 자체 SVG 정책이 라이선스 리스크를 0으로 유지 — 유지.
- **분석 도구(애널리틱스)**: 개인 창고 성격 + 서버 없음 — 불필요.

---

## 5. 실행 순서와 리스크

1. 보고서 커밋 → Wave 0(리팩터·리네임, index.html 바이트 동일 검증) → Wave 1(챕터 4개, 챕터별 완결: 작성→SVG→윤문→check) → B5 연쇄 갱신 → Wave 2 기능 → 최종 --check/--stats/브라우저 확인.
2. **리스크**: 4챕터 ≈ 2.6만자+SVG ~16개가 최대 작업량. 시간 부족 시 `routine`을 백로그 이월하되 pages/nav/home은 실제 추가된 챕터만 반영.
3. **주의**: ch15 extra의 TPO·백테스트 섹션은 삭제하지 않고 개요로 남겨 신규 챕터와 상호 링크(기존 주장 보존 규칙).

---

## 6. 실행 결과 (완료)

- **Wave 0 완료**: `build.py`가 `pages` 인덱스 대신 페이지 id로 `chapters/{pid}.html`을 매핑. 파셜·이미지 디렉터리 전량 id 기반으로 리네임. 리팩터 단계에서 `index.html` 바이트 동일 확인 후 커밋.
- **Wave 1 완료**: `profile`(6,154자) · `markets`(5,055자) · `risk`(5,001자) · `routine`(4,856자) 추가, SVG 17개 신규 제작, 각주+출처+색인(LEX) 포함. `실전` 그룹 신설, lexicon 20·notes 21로 재번호, home 카드·구조표·면책 문구, map·extra·indicators·relations 상호 링크 갱신. 색인 138→166.
- **윤문/맞춤법**: 신규 4챕터 em dash 전량 제거(하우스 규약), 맞춤법 검사 4회 실행 후 실수정만 반영 — `기대값`→`기댓값`(기존 챕터 표기와 통일), `틀려지는`→`깨지는`, `묻는 질문`→`문항`, `하회`→`종가가 깨면`, `수량이 작아지고`→`줄고`, 조사·쉼표 오류 3건. 도메인 용어(POC·펀딩비·미결제약정·오더블록 등)와 관용 표기는 유지.
- **Wave 2 완료**: C1 본문 전문 검색(h3 단위 런타임 인덱스, 스니펫+`#page/sec` 딥링크), C2 섹션 딥링크(`#page/sec-id` 파싱·렌더 후 scrollIntoView·data-scroll 클릭 시 pushState), C3 SEO 번들(description·canonical·OG·twitter·theme-color·favicon.svg·robots.txt·sitemap.xml·404.html·JSON-LD Book), C4 인쇄 CSS(사이드바·메모 숨김, 전 페이지 출력 — A4 PDF 생성 확인), C5 localStorage 파싱/쓰기 전면 try/catch(`loadRead`·`saveKey` 도입).
- **검증**: `build.py --check` errors 0 / warnings 0, 전 챕터 길이 범위 내. Playwright 실브라우저 확인 — `#risk/sec-risk-3` 직접 진입, 검색 딥링크 이동, 손상된 localStorage에서 렌더 생존, JS 오류 0.
- **GitNexus**: h5plain 인덱스 루트가 `~`이고 HTML 내 `<script>`는 심볼 추출 대상이 아니라 `impact`/`detect_changes` 미적용(이전 세션과 동일 사유).
- **Wave 3 완료**: D1 CI(check.yml, push/PR에서 `build.py --check`), D2 스크롤스파이(IO+스크롤, `a.here`), D3 각주·출처 호버 팝오버(스크롤 추적, cit 포함), D4 메모 Markdown/JSON 내보내기, D5 읽기 위치·이어 읽기 칩(별도 `chart-grammar-pos` 키 — readKey 무변경으로 하위호환), D6 a11y(aria-current/expanded, 스킵 버튼, focus-visible, 입력 aria-label), D7 content-visibility(figure/card/table, 인쇄 해제), D10 `init()` 제거.
- **부가 수정**: 모바일(<980px) 사이드바가 shrink-to-fit 456px로 화면 밖으로 완전히 빠지지 않아 좌측 클릭을 가로채던 기존 결함 — `width:280px` 명시로 수정.
- **검증**: `--check` 0/0. Playwright — 스파이 `.here`, 칩 표시·href, 팝오버 표시·이탈 숨김, aria 토글, MD/JSON 다운로드 내용, 섹션 딥링크 top≈0, 모바일 사이드바 완전 이탈, A4 PDF 정상, JS 오류 0.
- **남은 것**: D8(SSG 전환 — 구조 변경으로 보류), D9(다크모드 — 정체성 우선), `routine`이 목표 하단(4,856자) 근처라 향후 사례 추가 여지.
