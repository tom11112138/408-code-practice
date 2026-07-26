.PHONY: help build up down logs migrate create-admin seed examples clean backup

help:
	@echo "408 Code Practice - 常用命令"
	@echo ""
	@echo "  make build          构建判题镜像与 compose 服务"
	@echo "  make up             启动服务"
	@echo "  make down           停止服务"
	@echo "  make logs           查看后端日志"
	@echo "  make migrate        运行数据库迁移"
	@echo "  make create-admin   创建管理员账号"
	@echo "  make seed           导入示例题"
	@echo "  make examples       同 seed"
	@echo "  make backup         备份数据与图片"
	@echo "  make clean          清理临时判题目录"

build:
	docker build -t 408-judge:latest ./judge-image
	docker compose build

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f backend

migrate:
	docker compose exec backend alembic upgrade head

create-admin:
	docker compose exec backend python -m app.scripts.create_admin

seed: examples

examples:
	docker compose exec backend python -m app.scripts.seed_examples

backup:
	bash scripts/backup.sh

clean:
	sudo rm -rf /tmp/408-judge/*
