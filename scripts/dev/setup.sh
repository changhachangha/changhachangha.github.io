#!/bin/sh
# make setup — 새 워크트리를 make verify가 돌 수 있는 상태로 만든다.
# 이 레포의 검사는 python3 표준 라이브러리만 쓴다. 설치할 패키지가 없으므로
# 캐시도 쓰지 않고, python3가 있고 실제로 실행되는지만 확인한다. 여러 번 돌려도 안전하다.
set -eu
PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "setup: $PY 없음 — python3를 설치하세요" >&2
  exit 1
fi
# 명령은 있어도 실행이 실패할 수 있다 (예: 명령줄 도구가 없는 Mac의 /usr/bin/python3 스텁)
RC=0
VER="$("$PY" --version 2>&1)" || RC=$?
if [ "$RC" -ne 0 ]; then
  LINE="$(printf '%s\n' "$VER" | head -n 1)"
  echo "setup: $PY --version 실패 (exit $RC${LINE:+: $LINE})" >&2
  exit 1
fi
case "$VER" in
  "Python 3."*) ;;
  *) echo "setup: ${PY}가 python3가 아님 ($(printf '%s\n' "$VER" | head -n 1))" >&2; exit 1 ;;
esac
echo "setup: ok ($VER, 설치할 의존성 없음)"
