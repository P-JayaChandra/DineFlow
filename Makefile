.PHONY: help install backend frontend migrate test docker-up docker-down docker-logs clean

help:
	@echo "DineFlow commands: install backend frontend migrate test docker-up docker-down docker-logs clean"

install:
	python -m pip install -r backend/requirements.txt

backend:
	cd backend && python manage.py runserver 0.0.0.0:8000

frontend:
	cd frontend && npm install && npm run dev -- --host 0.0.0.0

migrate:
	cd backend && python manage.py migrate

test:
	cd backend && python manage.py test

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

clean:
	docker compose down --remove-orphans
