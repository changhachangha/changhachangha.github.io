#!/usr/bin/env python3
"""가격의 문법 — SVG 다크(먹) 변형 생성기.

images/{페이지id}/x.svg → images/{페이지id}/x.dark.svg
먹 모드에서 index.html의 swapFigs()가 img.src를 .dark.svg로 스왑한다.

기본 SVG의 캔버스 배경 rect(#f7f1e6 full-bleed)는 CSS --plate가 담당하므로
기본 파일에서는 제거한다(테마별 도판 배경 추종). 다크 변형에는 #161310
캔버스를 다시 칠해 두어 인쇄 등 스왑이 못 이루는 경로에서도 읽히게 한다.

용법:
    python3 scripts/make_dark.py                전체 .dark.svg 재생성
    python3 scripts/make_dark.py --check        재생성 결과와 디스크 비교 (쓰기 없음)
    python3 scripts/make_dark.py --strip-plate  기본 SVG의 캔버스 배경 rect 제거
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "images"

DARK_BG = "#161310"
DARK_INK = "#b5a98f"  # elliott-wave 등 Inkscape 산출물의 black 스트로크 대체값

# 라이트 도판 팔레트 → 먹 도판 팔레트 (index.html html[data-dark] 기준)
HEX_MAP = {
    "#f7f1e6": "#1f1b15",  # 판 안쪽 칩/패널 (캔버스 rect는 별도 처리)
    "#faf6ee": "#1f1b15",  # paper-2
    "#fffdf8": "#262119",  # 카드/입력 배경 → th-bg
    "#efe6d8": "#25201a",  # memo-bg
    "#4a453c": "#b5a98f",  # 도판 잉크/라벨 → ink-soft
    "#8a7f70": "#8d8171",  # faint
    "#6b6355": "#9a8d78",  # 중간톤 보조선
    "#ddd3c3": "#39322a",  # rule
    "#b7ab98": "#6e6252",  # 옅은 장식
    "#d8cdb8": "#7a6c58",
    "#2c5a4c": "#5fae93",  # bull/pine
    "#8f3d3a": "#d18477",  # bear
    "#b08948": "#cfa75e",  # gold
}

SVG_OPEN_RE = re.compile(r"<svg\b[^>]*>")
RECT_RE = re.compile(r"<rect\b[^>]*?/?>")
COMMENT_RE = re.compile(r"\s*(<!--.*?-->\s*)*", re.S)
HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
BLACK_RE = re.compile(r"\bblack\b")


def iter_svgs():
    for f in sorted(IMG_DIR.glob("*/*.svg")):
        if not f.name.endswith(".dark.svg"):
            yield f


def _num(attr, tag):
    m = re.search(attr + r'="([\d.]+)', tag)
    return float(m.group(1)) if m else None


def canvas_size(src):
    """(width, height) — viewBox 우선, 없으면 width/height 속성."""
    m = SVG_OPEN_RE.search(src)
    if not m:
        return None
    tag = m.group(0)
    vb = re.search(r'viewBox="([^"]+)"', tag)
    if vb:
        p = vb.group(1).split()
        if len(p) == 4:
            return float(p[2]), float(p[3])
    w, h = _num("width", tag), _num("height", tag)
    return (w, h) if w and h else None


def find_canvas_rect(src):
    """svg 태그 직후(주석 무시) 오는 full-bleed #f7f1e6 rect의 span. 없으면 None."""
    m = SVG_OPEN_RE.search(src)
    size = canvas_size(src)
    if not m or not size:
        return None
    pos = m.end()
    cm = COMMENT_RE.match(src, pos)
    pos = cm.end() if cm else pos
    rm = RECT_RE.match(src, pos)
    if not rm:
        return None
    tag = rm.group(0)
    if 'fill="#f7f1e6"' not in tag:
        return None
    w, h = _num("width", tag), _num("height", tag)
    if w is None or h is None:
        return None
    if abs(w - size[0]) < 1 and abs(h - size[1]) < 1:
        return rm.span()
    return None


def strip_plate(src):
    """기본 SVG에서 캔버스 배경 rect를 제거한다. 배경은 CSS --plate가 칠한다."""
    span = find_canvas_rect(src)
    if not span:
        return src, False
    return src[: span[0]] + src[span[1] :], True


def gen_dark(src):
    """기본 SVG 문자열 → 다크 변형 문자열 (결정적)."""
    src, _ = strip_plate(src)
    def repl(m):
        return HEX_MAP.get(m.group(0).lower(), m.group(0))
    out = HEX_RE.sub(repl, src)
    out = BLACK_RE.sub(DARK_INK, out)
    size = canvas_size(out)
    if size:
        w = ("%g" % size[0])
        h = ("%g" % size[1])
        rect = f'<rect width="{w}" height="{h}" fill="{DARK_BG}"/>'
        out = SVG_OPEN_RE.sub(lambda m: m.group(0) + "\n  " + rect, out, count=1)
    return out


def unknown_hexes(src):
    return sorted({h for h in HEX_RE.findall(src) if h.lower() not in HEX_MAP})


def dark_path(f):
    return f.with_name(f.name[:-4] + ".dark.svg")


def check():
    errors, warns = [], []
    for f in iter_svgs():
        src = f.read_text(encoding="utf-8")
        if find_canvas_rect(src):
            warns.append(f"{f.relative_to(ROOT)}: 캔버스 배경 rect 있음 — --strip-plate 필요")
        unk = unknown_hexes(src)
        if unk:
            warns.append(f"{f.relative_to(ROOT)}: 매핑 없는 색 {', '.join(unk)}")
        d = dark_path(f)
        expected = gen_dark(src)
        if not d.exists():
            errors.append(f"{d.relative_to(ROOT)}: 파일 없음 — make_dark.py 실행 필요")
        elif d.read_text(encoding="utf-8") != expected:
            errors.append(f"{d.relative_to(ROOT)}: 원본과 불일치 — make_dark.py 재실행 필요")
    for w in warns:
        print("warn ", w)
    for e in errors:
        print("ERROR", e)
    print(f"-- errors {len(errors)} / warnings {len(warns)}")
    return 1 if errors else 0


def generate():
    n = 0
    for f in iter_svgs():
        out = gen_dark(f.read_text(encoding="utf-8"))
        d = dark_path(f)
        if not d.exists() or d.read_text(encoding="utf-8") != out:
            d.write_text(out, encoding="utf-8")
            n += 1
        unk = unknown_hexes(f.read_text(encoding="utf-8"))
        if unk:
            print(f"warn  {f.relative_to(ROOT)}: 매핑 없는 색 {', '.join(unk)}")
    print(f".dark.svg {n}개 갱신")


def strip_all():
    n = 0
    for f in iter_svgs():
        src = f.read_text(encoding="utf-8")
        out, changed = strip_plate(src)
        if changed:
            f.write_text(out, encoding="utf-8")
            n += 1
    print(f"캔버스 배경 rect 제거: {n}개 파일")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--check" in args:
        sys.exit(check())
    if "--strip-plate" in args:
        strip_all()
    else:
        generate()
