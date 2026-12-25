#!/usr/bin/env python3
"""make verify — 이 레포의 검증 전부를 병렬로 돌린다.

단계 (서로 독립이라 동시에 돈다. 출력은 아래 순서대로 모아 찍는다):
  syntax       scripts/**/*.py 컴파일 + scripts/dev/*.sh `bash -n` (파일을 쓰지 않음)
  build-check  python3 scripts/build.py --check      (CI .github/workflows/check.yml 과 같은 명령)
  dark-check   python3 scripts/make_dark.py --check  (docs/STYLE_GUIDE·display 보고서의 동기화 검사)

하나라도 0이 아닌 종료코드(신호로 죽은 경우 포함)이면 실패한다.
검사 스크립트가 요약 줄(`-- errors N / warnings M`)을 내지 않거나
문법 검사 대상이 0개여도 "검사가 돌지 않음"으로 보고 실패한다.
"""
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable or "python3"
SUMMARY_RE = re.compile(r"^-- errors \d+ / warnings \d+$", re.M)


def run(cmd):
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE,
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


def script_step(script):
    def fn():
        rc, out = run([PY, script, "--check"])
        if rc == 0 and not SUMMARY_RE.search(out):
            rc = 1
            out += f"ERROR {script}: 요약 줄이 없음 — 검사가 끝까지 돌지 않음\n"
        return rc, out
    return fn


STEPS = [
    ("syntax", step_syntax),
    ("build-check", script_step("scripts/build.py")),
    ("dark-check", script_step("scripts/make_dark.py")),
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
