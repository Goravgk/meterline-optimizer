# AI Cost Optimizer

AI workload analysis and LLM cost optimization platform.

## Stack

- React 18 + Vite + Tailwind CSS
- Python 3.11
- Django 5 + Django REST Framework
- PostgreSQL
- Pydantic
- Pytest
- Ruff + Mypy

## Project structure

- frontend/: React application
- backend/: Django API and optimization engine

## Backend setup

cd backend

python -m venv .venv

# Activate environment
# Windows:
.venv\Scripts\activate

# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt

python manage.py migrate
python manage.py runserver

## Frontend setup

cd frontend

npm install
npm run dev

## Health endpoint

GET http://localhost:8000/api/health/

Expected response:

{"status": "ok"}

## Backend quality checks

ruff check backend
mypy backend
pytest backend

## Pricing data

Pricing data is maintained in:

backend/engine/pricing_data.json

All prices are verified against official provider documentation.