"""setup.sh / health.sh 재현 테스트 (make verify의 tool-tests 단계가 돌린다).

바깥에 요청을 보내지 않는다: curl과 python은 가짜 셸 함수로 바꾸고 PATH에서 뺀다.
"""
import locale
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
SETUP = str(DEV / "setup.sh")
HEALTH = str(DEV / "health.sh")


def utf8_locale():
    """이 기계에 있는 UTF-8 로케일 이름 하나 (없으면 None).
    make setup은 보통 UTF-8 로케일에서 돌고, 그때만 드러나는 셸 버그가 있다
    (bash 3.2는 $PY 바로 뒤의 한글 바이트를 변수 이름에 붙인다)."""
    names = [os.environ.get(k, "") for k in ("LC_ALL", "LC_CTYPE", "LANG")]
    names += ["C.UTF-8", "C.utf8", "en_US.UTF-8", "en_US.utf8"]
    saved = locale.setlocale(locale.LC_CTYPE)
    try:
        for name in names:
            if not name.lower().replace("-", "").endswith(".utf8"):
                continue
            try:
                locale.setlocale(locale.LC_CTYPE, name)
            except locale.Error:
                continue
            return name
        return None
    finally:
        locale.setlocale(locale.LC_CTYPE, saved)


UTF8 = utf8_locale()

# 가짜 curl과 python은 셸 함수다. 새로 만든 실행 파일은 macOS에서 처음 실행할 때
# 수십 ms씩 걸려서, 파일 대신 함수를 정의한 뒤 같은 셸에서 대상 스크립트를 읽어 돌린다.
FAKES = r"""
curl() {
  echo called >>"$FAKE_LOG"
  fmt=
  while [ $# -gt 0 ]; do
    if [ "$1" = -w ]; then shift; fmt="$1"; fi
    shift
  done
  if [ -n "${FAKE_ERR:-}" ]; then echo "$FAKE_ERR" >&2; fi
  printf "$(printf '%s' "$fmt" | sed "s/%{http_code}/${FAKE_CODE:-000}/")"
  return "${FAKE_RC:-0}"
}
fakepy() {
  if [ -n "${FAKE_PY_ERR:-}" ]; then printf '%s\n' "$FAKE_PY_ERR" >&2; fi
  if [ -n "${FAKE_PY_OUT:-}" ]; then printf '%s\n' "$FAKE_PY_OUT"; fi
  return "${FAKE_PY_RC:-0}"
}
"""


class ShellTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="shell-test."))
        self.addCleanup(shutil.rmtree, str(self.tmp), True)
        # PATH에는 기본 도구만 둔다 (진짜 curl·python이 불리지 않게)
        self.bare = self.tmp / "bare"
        self.bare.mkdir()
        for tool in ("sed", "tr", "tail", "head"):
            os.symlink(shutil.which(tool), str(self.bare / tool))
        self.log = self.tmp / "curl.log"

    def sh(self, path, env, fakes=True):
        e = {"PATH": str(self.bare), "FAKE_LOG": str(self.log)}
        if UTF8:  # 실제 make setup처럼 UTF-8 로케일에서 돌린다
            e.update(LANG=UTF8, LC_ALL=UTF8)
        e.update(env)
        code = (FAKES if fakes else "") + '\n. "$1"\n'
        p = subprocess.run(["/bin/sh", "-c", code, "sh", path], env=e, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout, p.stderr

    def health(self, **env):
        env.setdefault("HEALTH_URL", "https://example.invalid/")
        return self.sh(HEALTH, env)

    def setup(self, **env):
        env.setdefault("PYTHON", "fakepy")
        return self.sh(SETUP, env)

    def curl_calls(self):
        return self.log.read_text().count("called") if self.log.exists() else 0

    # setup.sh
    def test_setup_ok(self):
        rc, out, _ = self.setup(FAKE_PY_OUT="Python 3.9.6")
        self.assertEqual(rc, 0)
        self.assertIn("setup: ok (Python 3.9.6", out)

    def test_setup_version_fails(self):
        # 명령은 있지만 실행이 실패한다 (명령줄 도구가 없는 Mac의 python3 스텁)
        rc, out, err = self.setup(FAKE_PY_RC="1",
                                  FAKE_PY_ERR="xcrun: error: invalid active developer path\nsecond line")
        self.assertNotEqual(rc, 0)
        self.assertNotIn("setup: ok", out)
        self.assertEqual(len(err.strip().splitlines()), 1, err)
        self.assertIn("--version 실패 (exit 1: xcrun: error", err)

    def test_setup_not_python3(self):
        # UTF8이 있으면 그 로케일에서 돈다 (고치기 전 bash 3.2: "PY\xea: unbound variable")
        rc, out, err = self.setup(FAKE_PY_OUT="Python 2.7.18")
        self.assertEqual(rc, 1, err)
        self.assertNotIn("setup: ok", out)
        self.assertEqual(err.strip().splitlines(), ["setup: fakepy가 python3가 아님 (Python 2.7.18)"])

    def test_setup_missing(self):
        rc, _, err = self.setup(PYTHON=str(self.tmp / "nope"))
        self.assertNotEqual(rc, 0)
        self.assertIn("없음", err)

    # health.sh
    def test_health_ok(self):
        rc, out, _ = self.health(FAKE_CODE="200")
        self.assertEqual((rc, out.strip()), (0, "health: ok https://example.invalid/ 200"))
        self.assertEqual(self.curl_calls(), 1)

    def test_health_non_200(self):
        rc, out, _ = self.health(FAKE_CODE="404")
        self.assertEqual((rc, out.strip()), (1, "health: FAIL https://example.invalid/ 404"))

    def test_health_unwritable_tmpdir_still_requests(self):
        # 고치기 전: 임시 파일을 못 만들어 요청 없이 no running target / 0
        rc, out, _ = self.health(FAKE_CODE="200", TMPDIR=str(self.tmp / "missing"))
        self.assertEqual((rc, out.strip()), (0, "health: ok https://example.invalid/ 200"))
        self.assertEqual(self.curl_calls(), 1)

    def test_health_unwritable_tmpdir_connection_refused(self):
        rc, out, _ = self.health(FAKE_CODE="000", FAKE_RC="7", TMPDIR=str(self.tmp / "missing"),
                                 FAKE_ERR="curl: (7) Failed to connect to example.invalid port 443")
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "health: no running target "
                         "(https://example.invalid/: Failed to connect to example.invalid port 443)")

    def test_health_connection_failures(self):
        for code in ("56",):  # 7(연결 거부)은 위에서 본다
            with self.subTest(curl_exit=code):
                rc, out, _ = self.health(FAKE_CODE="000", FAKE_RC=code, FAKE_ERR="curl: (%s) x" % code)
                self.assertEqual((rc, out.strip()),
                                 (0, "health: no running target (https://example.invalid/: x)"))

    def test_health_request_not_sent(self):
        # 잘못된 주소, 그 밖의 curl 오류: 요청을 보내지 못함 → 실패
        for code in ("3",):
            with self.subTest(curl_exit=code):
                rc, out, _ = self.health(FAKE_CODE="000", FAKE_RC=code, FAKE_ERR="curl: (%s) y" % code)
                self.assertEqual(rc, 1)
                self.assertEqual(out.strip(), "health: FAIL https://example.invalid/ (요청을 보내지 못함: y)")

    def test_health_no_curl(self):
        rc, out, _ = self.sh(HEALTH, {"HEALTH_URL": "https://example.invalid/"}, fakes=False)
        self.assertEqual(rc, 1)
        self.assertIn("요청을 보내지 못함: curl 없음", out)
        self.assertEqual(self.curl_calls(), 0)


if __name__ == "__main__":
    unittest.main()
