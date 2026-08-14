# Stage 1: Build React frontend

FROM node:20-slim AS frontend
WORKDIR /app
COPY frontend/package.json .
RUN npm install 
COPY frontend/ .
RUN npm run build
# Result: build React files in /app/dist

# Stage 2: Python backend + build frontend
FROM python:3.12-slim
WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev

COPY app/ app/
COPY --from=frontend /app/dist static/

ENV PATH="/app/.venv/bin:${PATH}"
ENV VIRTUAL_ENV="/app/.venv"

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

