FROM docker:29-cli AS docker-cli

FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 安装 Python 原生依赖的编译环境
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        gcc \
        libffi-dev \
        libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# 使用官方 Docker CLI，通过挂载的宿主机 Socket 启动隔离判题容器。
COPY --from=docker-cli /usr/local/bin/docker /usr/local/bin/docker

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# 数据目录（运行时通过 volume 挂载）
RUN mkdir -p /app/data/database /app/data/uploads/source /app/data/uploads/cropped /app/logs

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
