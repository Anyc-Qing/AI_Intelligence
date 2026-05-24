#!/bin/bash
# 每日 AI 情报采集与日报生成
# 建议通过 cron 或 launchd 在每天 08:00 运行

set -e
cd "$(dirname "$0")/.."

if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

python -m src.main daily
echo "[$(date)] Daily report completed"
