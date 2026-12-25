#!/bin/sh
# make health — 배포된 사이트(GitHub Pages)에 읽기 전용 GET 한 번.
#   200            → "health: ok <주소> 200", exit 0
#   접속 실패      → "health: no running target (<주소>: <오류>)", exit 0
#   200이 아닌 응답 → "health: FAIL <주소> <코드>", exit 1
URL="${HEALTH_URL:-https://changhachangha.github.io/}"
ERR_FILE="$(mktemp "${TMPDIR:-/tmp}/git-blog-health.XXXXXX")"
trap 'rm -f "$ERR_FILE"' EXIT
CODE="$(curl -sS -o /dev/null -w '%{http_code}' --max-time 10 "$URL" 2>"$ERR_FILE")"
RC=$?
if [ -z "$CODE" ] || [ "$CODE" = "000" ]; then
  MSG="$(tr '\n' ' ' <"$ERR_FILE" | sed 's/^curl: ([0-9]*) //; s/ *$//')"
  echo "health: no running target ($URL: ${MSG:-curl exit $RC})"
  exit 0
fi
if [ "$CODE" = "200" ]; then
  echo "health: ok $URL $CODE"
  exit 0
fi
echo "health: FAIL $URL $CODE"
exit 1
