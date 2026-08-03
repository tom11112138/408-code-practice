# 408 Code Practice

个人使用的 408 数据结构与算法大题练习系统，包含 FastAPI 后端、React
前端和隔离的 Docker C/C++ 判题器。

## 部署要求

- Linux 服务器
- Docker Engine 与 Docker Compose v2
- 建议至少 1 GB 可用内存

## 首次部署

```bash
git clone git@github.com:tom11112138/408-code-practice.git
cd 408-code-practice
cp .env.example .env
```

编辑 `.env`，至少将 `SECRET_KEY` 替换为随机长字符串。个人使用建议保持：

```env
ALLOW_REGISTRATION=false
JUDGE_VOLUME=408-judge-work
```

然后构建并启动：

```bash
docker build -t 408-judge:latest ./judge-image
docker compose up -d --build
docker compose exec backend python -m app.scripts.create_admin
```

浏览器访问 `http://服务器地址:8080`。前端会在 Nginx 镜像构建过程中自动
完成 TypeScript 检查和 Vite 生产构建，无需在服务器安装 Node.js。

## 常用操作

```bash
docker compose logs -f backend
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.scripts.seed_examples
docker compose down
```

持久数据位于 `data/`，建议定期备份 `data/database`、`data/uploads` 和
服务器上的 `.env`。判题临时文件使用 `408-judge-work` 命名卷，提交结束后
会自动清理。

## 本地验证

```bash
cd backend
python -m pytest tests -q

cd ../frontend
npm ci
npm run build
```
