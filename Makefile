# 작업공간 규격 v1 — make setup → 작업 → make verify → PR → make health
PYTHON ?= python3
export PYTHON

.DEFAULT_GOAL := help
.PHONY: help setup verify health

help:
	@echo "make setup   새 워크트리 준비 (python3 확인, 설치할 의존성 없음)"
	@echo "make verify  문법 검사 + build.py --check + make_dark.py --check + 도구 테스트 병렬 실행, 단계별 초 출력"
	@echo "make health  배포 사이트 https://changhachangha.github.io/ 에 GET 1회"
	@echo "            접속 불가는 기본 exit 0, HEALTH_REQUIRE=1 또는 HEALTH_URL=<주소>를 주면 exit 1 (엄격)"
	@echo "(verify-full 없음: sandbox가 막는 검사가 없어 verify가 검사 전부다)"

setup:
	@sh scripts/dev/setup.sh

verify:
	@$(PYTHON) scripts/dev/verify.py

health:
	@sh scripts/dev/health.sh
