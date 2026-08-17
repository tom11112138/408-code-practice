# 408 AI 算法练习

个人使用的 408 数据结构与算法大题练习系统。后端使用 FastAPI，前端使用
React，提交答案后由 DeepSeek 对照管理员配置的标准答案进行静态评审。

系统不会编译或运行用户代码。AI 会分析语法、题意符合度、算法逻辑、边界
情况、时间复杂度、空间复杂度，以及是否达到标准答案所定义的最优复杂度。

> AI 静态分析不能替代真实编译与运行验证，评审页面会显示模型置信度。

## 部署要求

- Linux 服务器
- Docker Engine 与 Docker Compose v2
- DeepSeek API Key

## 首次部署

```bash
git clone git@github.com:tom11112138/408-code-practice.git
cd 408-code-practice
cp .env.example .env
```

编辑 `.env`：

```env
SECRET_KEY=替换成随机长字符串
DEEPSEEK_API_KEY=你的DeepSeek_API_Key
DEEPSEEK_MODEL=deepseek-v4-pro
ALLOW_REGISTRATION=false
```

启动服务：

```bash
docker compose up -d --build
docker compose exec backend python -m app.scripts.create_admin
```

后端启动时会自动执行数据库迁移。浏览器访问
`http://服务器地址:8080`。

## 使用流程

1. 管理员创建题目。
2. 在“标准答案”页面分别配置 C/C++ 的函数声明、起始代码、标准答案、最优
   时间复杂度、最优空间复杂度和额外评审规则。
3. 用户提交答案并等待 DeepSeek 返回结构化评审。
4. 在提交记录中查看评分、错误、复杂度分析和修改建议。

标准答案和评审规则只发送给服务器端 DeepSeek API，不会返回给普通用户。

## 更新部署

```bash
git pull origin main
docker compose up -d --build
docker compose ps
docker compose logs -f backend
```

## 本地验证

```bash
cd backend
python -m pytest tests -q

cd ../frontend
npm ci
npm run build
```

持久数据位于 `data/`。请定期备份 `data/database`、`data/uploads` 和服务器
上的 `.env`，不要把包含 API Key 的 `.env` 提交到 Git。
