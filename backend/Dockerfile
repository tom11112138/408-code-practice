FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# 数据目录（运行时通过 volume 挂载）
RUN mkdir -p /app/data/database /app/data/uploads/source /app/data/uploads/cropped /app/logs

EXPOSE 8000

CMD ["sh", "-c", "python -m app.scripts.migrate && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1"]
