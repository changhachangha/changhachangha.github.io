#!/bin/sh
# make setup — 새 워크트리를 make verify가 돌 수 있는 상태로 만든다.
# 이 레포의 검사는 python3 표준 라이브러리만 쓴다. 설치할 패키지가 없으므로
# 캐시도 쓰지 않고, python3가 있는지만 확인한다. 여러 번 돌려도 안전하다.
set -eu
PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "setup: $PY 없음 — python3를 설치하세요" >&2
  exit 1
fi
echo "setup: ok ($("$PY" --version 2>&1), 설치할 의존성 없음)"
