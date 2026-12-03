# Build from the project root:  docker build -f deploy/Dockerfile .
FROM python:3.11-slim
WORKDIR /srv/backend
COPY backend/requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/postgres.txt
COPY backend/app/ app/
COPY frontend/ /srv/frontend/
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
