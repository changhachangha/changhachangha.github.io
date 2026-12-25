"""verify.py 판정의 재현 테스트 (make verify의 tool-tests 단계가 돌린다).

파일은 tempfile 아래에만 쓰고 끝나면 지운다. 레포에는 아무것도 쓰지 않는다.
"""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
ROOT = DEV.parents[1]
sys.path.insert(0, str(DEV))
import verify  # noqa: E402

BUILD_OUT = "== 검증 결과 ==\n모든 검사 통과\n-- errors 0 / warnings 0\n"


class SummaryTest(unittest.TestCase):
    def test_pass(self):
        for out in [
            BUILD_OUT,
            "-- errors 0 / warnings 0\n",
            "-- errors 0 / warnings 0\n\n\n",
            "== 검증 결과 ==\nwarn  색인 중복 무시됨: x (y)\n-- errors 0 / warnings 1\n",
            "warn  images/a/b.svg: 매핑 없는 색 #123456\n-- errors 0 / warnings 1\n",
            "경고: PAGE 마커 없음 — x\n" + BUILD_OUT,  # stderr 경고가 먼저 나옴
            "-- errors 0 / warnings 12\r\n",
        ]:
            with self.subTest(out=out):
                self.assertTrue(verify.summary_ok(out))

    def test_fail(self):
        S = "-- errors 0 / warnings 0"
        for out in [
            "",
            "\n\n",
            "모든 검사 통과\n",
            # 요약 줄 2번
            "-- errors 7 / warnings 0\n" + S + "\n",
            S + "\n" + S + "\n",
            BUILD_OUT + BUILD_OUT,
            # 전각 숫자 등 ASCII가 아닌 숫자
            "-- errors 0 / warnings \uff10\n",
            "-- errors \uff10 / warnings 0\n",
            "-- errors 0 / warnings \u0661\n",
            # errors가 0이 아님
            "-- errors 7 / warnings 0\n",
            # 요약 줄 뒤 추가 출력
            S + "\ndied early\n",
            S + "\nlate stderr\n",
            # 요약 줄과 비슷한 문구 6종
            "X " + S + "\n",
            S + " X\n",
            "-- errors 00 / warnings 0\n",
            "-- errors 0 / warnings\n",
            "-- errors 0 / warning 0\n",
            "--  errors 0 / warnings 0\n",
            # 줄 중간에만 요약 문구
            "log: " + S + "\n",
        ]:
            with self.subTest(out=out):
                self.assertFalse(verify.summary_ok(out))


MINI_INDEX = """<nav><a data-page="a">A</a></nav>
<!-- PAGE:a -->
<!-- /PAGE:a -->
<script>
    const pages = ["a"];
    const titles = { a: "A" };
    // LEXICON:BEGIN
    // LEXICON:END
</script>
"""


class StaleProbeTest(unittest.TestCase):
    """chapters/*.html만 고치고 build.py를 돌리지 않은 경우.
    build.py --check는 이것을 경고로만 내고 0으로 끝나므로 verify가 따로 잡는다."""

    def mini_tree(self):
        """build.py를 한 번 돌린 작은 사이트. (폴더, 챕터 파일)"""
        tmp = Path(tempfile.mkdtemp(prefix="verify-test."))
        self.addCleanup(shutil.rmtree, str(tmp), True)
        (tmp / "scripts").mkdir()
        (tmp / "chapters").mkdir()
        for f in ("build.py", "make_dark.py"):
            shutil.copy(str(ROOT / "scripts" / f), str(tmp / "scripts" / f))
        (tmp / "index.html").write_text(MINI_INDEX, encoding="utf-8")
        chapter = tmp / "chapters" / "a.html"
        chapter.write_text("<h2>A</h2>\n", encoding="utf-8")
        rc, out = verify.run([verify.PY, "-B", "scripts/build.py"], cwd=tmp)
        self.assertEqual(rc, 0, out)
        return tmp, chapter

    def test_stale_probe(self):
        tmp, chapter = self.mini_tree()
        code = verify.probe_code("scripts/build.py", verify.BUILD_COUNT, verify.BUILD_STALE)

        def stale():
            rc, out = verify.probe(code, cwd=tmp)
            self.assertEqual(rc, 0, out)
            self.assertEqual(verify.COUNT_RE.search(out).group(1), "1", out)
            return verify.STALE_RE.search(out).group(1) == "1"

        files = sorted(str(p) for p in tmp.rglob("*"))
        self.assertFalse(stale())  # 깨끗한 상태
        self.assertEqual(files, sorted(str(p) for p in tmp.rglob("*")))  # 파일을 쓰지 않음
        with chapter.open("a", encoding="utf-8") as f:
            f.write("<p>added</p>\n")
        self.assertTrue(stale())  # 챕터만 고치고 빌드하지 않음

    def test_build_check_step_fails_when_stale(self):
        # make verify가 실제로 쓰는 STEPS의 build-check 단계를 작은 사이트에서 돌린다.
        # STEPS의 stale_expr 연결이나 script_step의 낡음 분기가 빠지면 여기서 실패한다.
        tmp, chapter = self.mini_tree()
        step = dict(verify.STEPS)["build-check"]
        real_run = verify.run
        self.addCleanup(setattr, verify, "run", real_run)
        # build.py --check는 내용 규칙(분량 등)을 보므로 통과한 출력으로 바꾸고, 낡음 검사는 진짜로 돌린다
        verify.run = lambda cmd, cwd=None: (0, BUILD_OUT) if "--check" in cmd else real_run(cmd, cwd=tmp)

        rc, out = step()
        self.assertEqual(rc, 0, out)
        self.assertIn("검사 대상: 페이지 1", out)
        with chapter.open("a", encoding="utf-8") as f:
            f.write("<p>added</p>\n")
        rc, out = step()
        self.assertEqual(rc, 1, out)
        self.assertIn("index.html이 chapters/*.html보다 낡음", out)


if __name__ == "__main__":
    unittest.main()
