"""兼容旧版 create_all 数据库的自动迁移入口。"""
from __future__ import annotations

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.core.database import engine


def main() -> None:
    config = Config("alembic.ini")
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    # 旧版服务可能只通过 SQLAlchemy create_all 建表，从未写入 alembic_version。
    # 先根据实际列结构标记已有版本，再执行正常升级，避免重复创建表。
    if tables and "alembic_version" not in tables:
        revision = "0001"
        if "problem_templates" in tables:
            columns = {column["name"] for column in inspector.get_columns("problem_templates")}
            if "reference_solution" in columns:
                revision = "0002"
        command.stamp(config, revision)

    command.upgrade(config, "head")


if __name__ == "__main__":
    main()
