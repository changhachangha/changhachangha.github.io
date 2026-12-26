#!/usr/bin/env python3
"""make verify — 이 레포의 검증 전부를 병렬로 돌린다.

단계 (서로 독립이라 동시에 돈다. 출력은 아래 순서대로 모아 찍는다):
  syntax       scripts/**/*.py 컴파일 + scripts/dev/*.sh `bash -n` (파일을 쓰지 않음)
  build-check  python3 scripts/build.py --check      (CI .github/workflows/check.yml 과 같은 명령)
  dark-check   python3 scripts/make_dark.py --check  (docs/STYLE_GUIDE·display 보고서의 동기화 검사)
  tool-tests   python3 -B -m unittest (scripts/dev/tests/test_*.py: 이 검증 도구 자신의 재현 테스트)

하나라도 0이 아닌 종료코드(신호로 죽은 경우 포함)이면 실패한다.
검사 스크립트의 요약 줄(`-- errors N / warnings M`)이 출력 전체에 정확히 1번,
비어 있지 않은 마지막 줄로, ASCII 숫자 errors 0으로 나오지 않거나
단계의 검사 대상(파일·페이지·SVG·테스트)이 0개여도 "검사가 돌지 않음"으로 보고 실패한다.
build-check는 index.html이 chapters/*.html보다 낡았을 때도 실패한다
(build.py --check는 이것을 경고로만 낸다. 같은 함수로 메모리에서만 비교하고 파일은 쓰지 않는다).
"""
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable or "python3"
# 통과로 읽는 요약 줄 (fullmatch, \d 대신 [0-9]: 전각 숫자 등은 받지 않는다)
SUMMARY_RE = re.compile(r"-- errors 0 / warnings [0-9]+")
# 요약 줄처럼 보이는 줄. 출력 전체에서 정확히 1줄이어야 한다
SUMMARY_LIKE_RE = re.compile(r"--\s*errors", re.I)
COUNT_RE = re.compile(r"(?:^|\n)targets=([0-9]+)\s*\Z")
STALE_RE = re.compile(r"^stale=([01])$", re.M)
TESTS_RE = re.compile(r"^Ran ([0-9]+) tests? in ", re.M)


def summary_ok(out):
    """요약 줄이 출력 전체에 정확히 1번, 비어 있지 않은 마지막 줄이고 errors 0일 때만 참."""
    lines = [l for l in out.split("\n") if l.strip()]
    if not lines or sum(1 for l in lines if SUMMARY_LIKE_RE.search(l)) != 1:
        return False
    return SUMMARY_RE.fullmatch(lines[-1].rstrip("\r")) is not None


def run(cmd, cwd=ROOT):
    p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout


def step_syntax():
    py = sorted(str(f.relative_to(ROOT)) for f in (ROOT / "scripts").rglob("*.py"))
    sh = sorted(str(f.relative_to(ROOT)) for f in (ROOT / "scripts" / "dev").glob("*.sh"))
    out, rc = [], 0
    for f in py:
        try:
            compile((ROOT / f).read_text(encoding="utf-8"), f, "exec")
        except (SyntaxError, ValueError, UnicodeDecodeError) as e:
            rc = 1
            out.append(f"ERROR {f}: {e}")
    for f in sh:
        r, o = run(["bash", "-n", f])
        if r != 0:
            rc = r
            out.append(f"ERROR {f}: bash -n exit {r}\n{o.rstrip()}")
    n = len(py) + len(sh)
    out.append(f"syntax: {len(py)} python + {len(sh)} shell files checked")
    if n == 0:
        rc = rc or 1
        out.append("ERROR syntax: 검사한 파일이 0개")
    return rc, "\n".join(out) + "\n"


def probe_code(script, count_expr, stale_expr=None):
    """검사 스크립트의 함수로 검사 대상 수(와 낡음 여부)를 출력하는 코드."""
    mod = Path(script).stem
    code = f"import sys; sys.path.insert(0, 'scripts'); import {mod}; "
    if stale_expr:
        code += f"print('stale=%d' % bool({stale_expr})); "
    return code + f"print('targets=%d' % len(list({count_expr})))"


def probe(code, cwd=ROOT):
    """(rc, 출력)을 돌려준다. -B: __pycache__를 쓰지 않음. 파일을 쓰지 않는다."""
    return run([PY, "-B", "-c", code], cwd=cwd)


def script_step(script, label, count_expr, stale_expr=None, stale_msg=None):
    """count_expr: 검사 스크립트와 같은 함수로 검사 대상을 나열하는 식.
    stale_expr: 참이면 실패시킬 '빌드 결과가 낡음' 식 (스크립트가 경고로만 내는 경우)."""
    count_code = probe_code(script, count_expr, stale_expr)

    def fn():
        # -u: stderr가 섞여도 출력 순서가 실제 순서와 같아야 마지막 줄을 믿을 수 있다
        rc, out = run([PY, "-u", script, "--check"])
        if rc == 0 and not summary_ok(out):
            rc = 1
            out += (f"\nERROR {script}: 요약 줄이 정확히 1번, 마지막 줄에, "
                    "errors 0으로 나오지 않음\n")
        crc, cout = probe(count_code)
        m = COUNT_RE.search(cout)
        if crc != 0 or not m:
            return rc or 1, out + f"{cout}\nERROR {script}: {label} 수를 세지 못함\n"
        if stale_expr:
            s = STALE_RE.search(cout)
            if not s:
                return rc or 1, out + f"{cout}\nERROR {script}: 낡음 여부를 확인하지 못함\n"
            if s.group(1) == "1":
                rc = rc or 1
                out += f"ERROR {script}: {stale_msg}\n"
        out += f"검사 대상: {label} {m.group(1)}\n"
        if int(m.group(1)) == 0:
            rc = rc or 1
            out += f"ERROR {script}: 검사 대상이 0개\n"
        return rc, out
    return fn


def step_tool_tests():
    """테스트 파일마다 별도 프로세스로 동시에 돌린다 (-B: __pycache__를 쓰지 않음)."""
    tests = ROOT / "scripts" / "dev" / "tests"
    mods = sorted(f.stem for f in tests.glob("test_*.py"))
    with ThreadPoolExecutor(max_workers=max(len(mods), 1)) as ex:
        res = list(ex.map(lambda m: run([PY, "-B", "-m", "unittest", m], cwd=tests), mods))
    rc = next((r for r, _ in res if r != 0), 0)
    out = "".join(f"{m}: {o.strip().splitlines()[-1] if o.strip() else ''}\n"
                  if r == 0 else f"{m}:\n{o}" for m, (r, o) in zip(mods, res))
    counts = [int(c.group(1)) if c else 0 for c in (TESTS_RE.search(o) for _, o in res)]
    n = sum(counts)
    out += f"검사 대상: 테스트 {n}\n"
    if n == 0 or 0 in counts:
        rc = rc or 1
        out += "ERROR tool-tests: 테스트 파일이 없거나 0개를 돈 파일이 있음\n"
    return rc, out


BUILD_COUNT = "build.page_ids(build.read_index())"
# build.py --check의 '파셜보다 오래됨' 경고와 같은 비교 (build.py:160)
BUILD_STALE = "(lambda s: build.build(s) != s)(build.read_index())"

STEPS = [
    ("syntax", step_syntax),
    ("build-check", script_step(
        "scripts/build.py", "페이지", BUILD_COUNT, stale_expr=BUILD_STALE,
        stale_msg="index.html이 chapters/*.html보다 낡음 — python3 scripts/build.py 실행 필요")),
    ("dark-check", script_step(
        "scripts/make_dark.py", "SVG", "make_dark.iter_svgs()")),
    ("tool-tests", step_tool_tests),
]


def timed(fn):
    t0 = time.monotonic()
    try:
        rc, out = fn()
    except Exception as e:  # 러너 자체 오류도 실패로 친다
        rc, out = 1, f"ERROR runner: {e!r}\n"
    return rc, out, time.monotonic() - t0


def describe(rc):
    return f"killed by signal {-rc}" if rc < 0 else f"exit {rc}"


def main():
    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=len(STEPS)) as ex:
        futs = [(name, ex.submit(timed, fn)) for name, fn in STEPS]
        results = [(name, *f.result()) for name, f in futs]
    total = time.monotonic() - t0

    failed = []
    for name, rc, out, _ in results:
        print(f"== {name}")
        sys.stdout.write(out)
        if rc != 0:
            failed.append(f"{name} ({describe(rc)})")
    if len(results) != len(STEPS):
        failed.append("runner (단계 수 불일치)")
    print()
    for name, _, _, sec in results:
        print(f"step={name} sec={sec:.1f}")
    if failed:
        print("verify FAILED: " + ", ".join(failed))
    print(f"verify total sec={total:.1f}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
