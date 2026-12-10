# 1단계: React 화면 빌드
FROM node:20-alpine AS frontend
WORKDIR /frontend
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# 2단계: FastAPI 서버 (화면 빌드 결과를 같은 이미지에 포함)
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY --from=frontend /frontend/dist ./static

ARG GIT_SHA=unknown
ENV GIT_SHA=${GIT_SHA} \
    STATIC_DIR=/app/static \
    DB_PATH=/app/data/office_supply.db \
    PYTHONUNBUFFERED=1

RUN mkdir -p /app/data
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
