ifeq ($(OS),Windows_NT)
SHELL := powershell.exe
.SHELLFLAGS := -NoProfile -Command
endif

.PHONY: help hello update install lint test coverage run check routes seed upgrade downgrade hooks \
	up up-dev down logs shell docker-stop docker-clean docker-clean-all psql docker-seed \
	docker-reset-data docker-upgrade docker-build

help:
	@echo Targets are help,hello,update,install,lint,test,coverage,run,check,routes,seed,upgrade,\
	downgrade,hooks,up,up-dev,down,logs,shell,docker-clean,docker-stop,docker-clean-all,psql, \
	docker-seed,docker-reset-data,docker-upgrade,docker-build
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
	uv run verify_env.py --stage 10 --usingcode False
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
up:
	docker compose up --build
up-dev:
	docker compose -f compose.yaml -f compose.dev.yaml up --build
down:
	docker compose down
logs:
	docker compose logs -f web
shell:
	docker compose exec web sh
docker-build:
	docker build -t tasktrail .
docker-stop:
	docker compose -f compose.yaml -f compose.dev.yaml stop
docker-clean:
	docker compose -f compose.yaml -f compose.dev.yaml down --remove-orphans
	-docker container prune -f --filter "label=com.docker.compose.project=tasktrail"
	-docker rm -f tasktrail-web tasktrail-dev broken-cmd broken-env broken-port
	-docker rmi tasktrail
	docker volume ls
	docker volume rm tasktrail_db-data
	docker rmi postgres:16
	docker image prune -f
docker-clean-all: docker-clean
	docker builder prune -f
psql:
	docker compose exec db psql -U tasktrail -d tasktrail
	docker-upgrade:
	docker compose run --rm web flask --app tasktrail db upgrade
docker-upgrade:
	docker compose run --rm web flask --app tasktrail db upgrade
docker-seed:
	docker compose run --rm web flask --app tasktrail seed
docker-reset-data:
	docker compose down -v
	docker compose up -d --build
	docker compose run --rm web flask --app tasktrail db upgrade
	docker compose run --rm web flask --app tasktrail seed