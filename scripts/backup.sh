#!/usr/bin/env bash
# 备份脚本：SQLite + 上传图片 + 配置
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA_DIR="${PROJECT_DIR}/data"
BACKUP_ROOT="${PROJECT_DIR}/backups"
TIMESTAMP="$(date '+%Y-%m-%d_%H-%M-%S')"
BACKUP_DIR="${BACKUP_ROOT}/${TIMESTAMP}"

mkdir -p "${BACKUP_DIR}"

echo "==> 备份目录: ${BACKUP_DIR}"

# 1. SQLite 安全备份（使用 .backup API，兼容 WAL）
DB_FILE="${DATA_DIR}/database/408.db"
if [ -f "${DB_FILE}" ]; then
    if command -v sqlite3 >/dev/null 2>&1; then
        echo "==> 使用 sqlite3 .backup 备份数据库"
        sqlite3 "${DB_FILE}" ".backup '${BACKUP_DIR}/408.db'"
    else
        # 退回到 Python sqlite3 backup API
        echo "==> sqlite3 命令不可用，使用 Python backup API"
        python3 - <<EOF
import sqlite3
src = sqlite3.connect("${DB_FILE}")
dst = sqlite3.connect("${BACKUP_DIR}/408.db")
with src:
    src.backup(dst)
dst.close()
src.close()
print("数据库备份完成")
EOF
    fi
    echo "==> 数据库已备份到 ${BACKUP_DIR}/408.db"
else
    echo "==> 警告：数据库文件不存在 ${DB_FILE}"
fi

# 2. 上传图片
if [ -d "${DATA_DIR}/uploads" ]; then
    echo "==> 备份上传图片"
    cp -r "${DATA_DIR}/uploads" "${BACKUP_DIR}/uploads"
    echo "==> 图片已备份到 ${BACKUP_DIR}/uploads"
fi

# 3. 配置文件示例
if [ -f "${PROJECT_DIR}/.env" ]; then
    cp "${PROJECT_DIR}/.env" "${BACKUP_DIR}/.env"
fi
if [ -f "${PROJECT_DIR}/docker-compose.yml" ]; then
    cp "${PROJECT_DIR}/docker-compose.yml" "${BACKUP_DIR}/docker-compose.yml"
fi

# 4. 生成恢复说明
cat > "${BACKUP_DIR}/RESTORE.md" <<'EOF'
# 恢复说明

1. 停止服务：
   ```bash
   docker compose down
   ```

2. 恢复数据库：
   ```bash
   cp backups/<timestamp>/408.db data/database/408.db
   ```

3. 恢复上传图片：
   ```bash
   cp -r backups/<timestamp>/uploads/* data/uploads/
   ```

4. 恢复配置（如需要）：
   ```bash
   cp backups/<timestamp>/.env .env
   ```

5. 启动服务：
   ```bash
   docker compose up -d
   ```

6. 验证：
   ```bash
   curl http://localhost:8080/api/health
   ```
EOF

echo "==> 备份完成: ${BACKUP_DIR}"
echo "==> 恢复说明见 ${BACKUP_DIR}/RESTORE.md"

# 清理超过 30 天的备份
find "${BACKUP_ROOT}" -maxdepth 1 -type d -mtime +30 -exec rm -rf {} + 2>/dev/null || true
echo "==> 已清理 30 天前的旧备份"
