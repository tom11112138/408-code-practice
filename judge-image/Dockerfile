FROM gcc:13-bookworm

# 安装最小工具集
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        libc6 \
    && rm -rf /var/lib/apt/lists/*

# 创建非 root 判题用户
RUN useradd -m -u 10001 judge

# 判题工作目录
RUN mkdir -p /work && chown -R judge:judge /work

# 切换为非 root 用户
USER judge

# 设置默认工作目录
WORKDIR /work

# 仅作为判题执行容器，不常驻服务
# 编译与运行均通过 docker run 临时调用
