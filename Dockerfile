FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY dashboard/package.json dashboard/package-lock.json ./
RUN npm ci
COPY dashboard/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUTF8=1 PYTHONUNBUFFERED=1 LLM_PROFILE=nvidia
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
COPY config/ config/
COPY data/ data/
COPY --from=frontend /build/dist dashboard/dist
EXPOSE 10000
CMD ["sh", "-c", "exec uvicorn app.dashboard_api:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1"]
