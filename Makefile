ifeq ($(OS),Windows_NT)
SHELL := powershell.exe
.SHELLFLAGS := -NoProfile -Command
endif

.PHONY: help hello update install lint test coverage run check routes seed upgrade downgrade hooks docker-build docker-run

help:
	@echo Targets are help,hello,update,install,lint,test,coverage,run,check,routes,seed,upgrade,downgrade,hooks,docker-build,docker-run
update:
	uv lock
	uv sync
hello:
	uv run hello.py
lint:
	uv run ruff check --fix
test:
	uv run pytest --cov-report=html --cov=src
	open htmlcov/index.html
coverage:
	open htmlcov/index.html
install:
	uv add --dev ruff
	uv add --dev pytest
	uv add --dev pytest-coverage
check:
	uv run verify_env.py --stage 9 --usingcode False
run:
	uv run flask --app tasktrail --debug run --port 8000
routes:
	uv run flask --app tasktrail routes --sort rule
seed:
	uv run flask --app tasktrail seed
upgrade:
	uv run flask --app tasktrail db upgrade
downgrade:
	uv run flask --app tasktrail db downgrade
hooks:
	uv run pre-commit install
docker-build:
	docker build -t tasktrail .
docker-run: docker-build
	docker run --rm --name tasktrail-web -p 8000:8000 --env-file .env tasktrail
