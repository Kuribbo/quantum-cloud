.PHONY: build up down logs run-local

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

run-local:
	cd backend && uvicorn app:app --reload --host 0.0.0.0 --port 8000
