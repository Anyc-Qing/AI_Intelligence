#!/bin/bash
# 每周 AI 情报周报生成
# 建议每周一 09:00 运行

set -e
cd "$(dirname "$0")/.."

if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

python -m src.main weekly
echo "[$(date)] Weekly report completed"
