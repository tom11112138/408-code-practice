"""创建管理员账号脚本

用法：
    python -m app.scripts.create_admin
    或指定参数：
    python -m app.scripts.create_admin --username admin --password <pwd>
"""
from __future__ import annotations

import argparse
import getpass
import sys

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.logging import logger, setup_logging
from app.core.security import hash_password
from app.models.user import User, UserRole


def create_admin(username: str, password: str, email: str | None = None) -> User:
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.username == username))
        if existing:
            print(f"用户名 {username!r} 已存在，是否重置密码？(y/N) ", end="", flush=True)
            choice = input().strip().lower()
            if choice != "y":
                print("已取消")
                sys.exit(0)
            existing.password_hash = hash_password(password)
            existing.role = UserRole.admin
            existing.is_active = True
            if email:
                existing.email = email
            db.add(existing)
            db.commit()
            db.refresh(existing)
            print(f"已重置管理员 {username!r} 的密码")
            return existing
        user = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.admin,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"管理员 {username!r} 创建成功 (id={user.id})")
        return user


def main() -> None:
    setup_logging()
    parser = argparse.ArgumentParser(description="创建管理员账号")
    parser.add_argument("--username", default="admin", help="管理员用户名")
    parser.add_argument("--password", default=None, help="管理员密码（不指定则交互输入）")
    parser.add_argument("--email", default=None, help="管理员邮箱（可选）")
    args = parser.parse_args()

    username = args.username.strip()
    if not username:
        print("用户名不能为空")
        sys.exit(1)

    password = args.password
    if not password:
        password = getpass.getpass("请输入管理员密码: ")
        confirm = getpass.getpass("再次输入密码: ")
        if password != confirm:
            print("两次输入的密码不一致")
            sys.exit(1)
    if len(password) < 6:
        print("密码长度至少 6 位")
        sys.exit(1)

    create_admin(username, password, args.email)
    logger.info("admin created username=%s", username)


if __name__ == "__main__":
    main()
