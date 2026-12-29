#!/bin/sh
# make health — 배포된 사이트(GitHub Pages)에 읽기 전용 GET 한 번.
#   200            → "health: ok <주소> 200", exit 0
#   접속 실패      → "health: no running target (<주소>: <오류>)", exit 0
#                    (이름 풀이·연결·TLS 연결·시간 초과·프록시 거부·빈 응답: curl exit 5 6 7 28 35 52 55 56)
#                    엄격 모드면 → "health: FAIL <주소> (접속할 수 없음: <오류>) (required)", exit 1
#   200이 아닌 응답 → "health: FAIL <주소> <코드>", exit 1
#   요청을 보내지 못함 → "health: FAIL <주소> (요청을 보내지 못함: <이유>)", exit 1
#                    (curl 없음, 잘못된 주소, 위에 없는 그 밖의 curl 오류)
# 엄격 모드(옵트인): HEALTH_REQUIRE=1 이거나 HEALTH_URL을 비어 있지 않게 줬을 때.
#   HEALTH_REQUIRE는 비어 있음·0·1만 받는다. 그 밖의 값은 요청 없이 "health: FAIL ..." / exit 1
#   (오타로 엄격 모드가 꺼진 채 통과하는 일을 막는다).
# 임시 파일을 쓰지 않는다: TMPDIR에 쓸 수 없어도 요청은 그대로 나간다.
case "${HEALTH_REQUIRE:-}" in
  ""|0) REQUIRE=0 ;;
  1) REQUIRE=1 ;;
  *)
    echo "health: FAIL (HEALTH_REQUIRE=$HEALTH_REQUIRE: 비어 있음·0·1만 받음)"
    exit 1 ;;
esac
if [ -n "${HEALTH_URL:-}" ]; then REQUIRE=1; fi
URL="${HEALTH_URL:-https://changhachangha.github.io/}"
if ! command -v curl >/dev/null 2>&1; then
  echo "health: FAIL $URL (요청을 보내지 못함: curl 없음)"
  exit 1
fi
# 오류 문구(stderr)와 응답 코드(-w)를 한 출력으로 받고, 코드는 표지를 붙여 가려낸다
OUT="$(curl -sS -o /dev/null -w 'health-http-code=%{http_code}\n' --max-time 10 "$URL" 2>&1)"
RC=$?
CODE="$(printf '%s\n' "$OUT" | sed -n 's/.*health-http-code=\([0-9]*\).*/\1/p' | tail -n 1)"
MSG="$(printf '%s\n' "$OUT" | sed 's/health-http-code=[0-9]*//; s/^curl: ([0-9]*) //' | tr '\n' ' ' | sed 's/^ *//; s/ *$//')"
if [ -n "$CODE" ] && [ "$CODE" != "000" ]; then
  if [ "$CODE" = "200" ]; then
    echo "health: ok $URL $CODE"
    exit 0
  fi
  echo "health: FAIL $URL $CODE"
  exit 1
fi
case "$RC" in
  5|6|7|28|35|52|55|56)
    if [ "$REQUIRE" = 1 ]; then
      echo "health: FAIL $URL (접속할 수 없음: ${MSG:-curl exit $RC}) (required)"
      exit 1
    fi
    echo "health: no running target ($URL: ${MSG:-curl exit $RC})"
    exit 0 ;;
esac
echo "health: FAIL $URL (요청을 보내지 못함: ${MSG:-curl exit $RC})"
exit 1
