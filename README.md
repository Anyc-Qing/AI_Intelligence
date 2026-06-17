# AI Intelligence Hub

AI 情报分析系统 — 追踪最新大模型、对比 AI 编程工具、自动生成日报与周报。

## 功能概览

| 模块 | 说明 |
|------|------|
| **模型追踪** | 14+ 主流模型，多版本管理，含 GPT/Codex/Claude/DeepSeek/通义/GLM 等 |
| **工具对比** | 12+ AI 编程工具，Cursor / Codex / Claude Code / Trae / 通义灵码等 |
| **情报采集** | RSS 自动采集国际国内 AI 资讯 |
| **日报** | 每日自动汇总模型动态、工具更新、国内资讯 |
| **周报** | 每周趋势分析、深度工具对比、行动建议 |
| **企业架构治理** | 领域边界校验、准确性链路、报告审批与分发策略 |
| **可扩展** | YAML 配置 + CLI 命令，轻松添加新模型/工具/信源 |

## 快速开始

```bash
# 1. 创建虚拟环境并安装依赖
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. 查看系统状态
python -m src.main status

# 3. 采集情报并生成日报
python -m src.main daily

# 4. 生成周报
python -m src.main weekly

# 5. 查看编程工具对比
python -m src.main tools --detail

# 6. 国际国内对比
python -m src.main compare

# 7. 企业架构与治理
python -m src.main architecture
python -m src.main boundary-check
python -m src.main governance --type weekly --risk high
python -m src.main enterprise-report
```

## 命令参考

```bash
python -m src.main collect          # 仅采集 RSS 情报
python -m src.main daily            # 采集 + 生成日报
python -m src.main daily --no-collect # 用已有数据生成日报
python -m src.main weekly           # 生成周报
python -m src.main models           # 查看所有模型
python -m src.main models --region domestic  # 仅国内模型
python -m src.main tools            # 工具排名
python -m src.main tools --region international --detail
python -m src.main compare          # 国际国内工具对比
python -m src.main architecture     # 企业架构摘要
python -m src.main roadmap          # 四阶段实施路线图
python -m src.main boundary-check   # 领域与数据边界校验
python -m src.main governance --type weekly --risk high  # 治理策略查看
python -m src.main enterprise-report # 企业级治理报告
python -m src.main add-tool --file examples/add_tool_template.json
python -m src.main add-model --file examples/add_model_template.json
python -m src.main status           # 系统状态
```

## 目录结构

```
AI_Intelligence/
├── config/
│   ├── models.yaml          # 模型注册表（版本、评分、国内访问）
│   ├── coding_tools.yaml    # 编程工具对比数据
│   ├── sources.yaml         # RSS 情报源
│   ├── report_governance.yaml     # 报告治理策略
│   ├── enterprise_architecture.yaml # 企业架构与路线图
│   ├── risk_register.yaml          # 风险台账与缓解策略
│   └── settings.yaml              # 全局配置
├── src/
│   ├── collectors/          # RSS 采集
│   ├── analyzers/           # 模型追踪 & 工具对比
│   ├── architecture/        # 领域边界与架构基线
│   ├── governance/          # 准确性链路与报告治理
│   ├── reports/             # 日报 & 周报生成
│   └── main.py              # CLI 入口
├── data/
│   ├── raw/                 # 原始采集数据 (JSON)
│   ├── daily/               # 日报 (Markdown)
│   └── weekly/              # 周报 (Markdown)
├── scripts/
│   ├── run_daily.sh         # 每日定时脚本
│   └── run_weekly.sh        # 每周定时脚本
└── examples/                # 添加模型/工具的 JSON 模板
```

## 自动化调度

### macOS (launchd)

```bash
# 编辑 plist 中的 PROJECT_PATH 为实际路径
sed -i '' "s|PROJECT_PATH|$(pwd)|g" scripts/com.ai-intelligence.daily.plist
mkdir -p data/logs
cp scripts/com.ai-intelligence.daily.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.ai-intelligence.daily.plist
```

### Linux/macOS (cron)

```bash
chmod +x scripts/run_daily.sh scripts/run_weekly.sh

# 编辑 crontab
crontab -e

# 每天 08:00 生成日报
0 8 * * * /path/to/AI_Intelligence/scripts/run_daily.sh

# 每周一 09:00 生成周报
0 9 * * 1 /path/to/AI_Intelligence/scripts/run_weekly.sh
```

## 扩展指南

### 添加新 AI 编程工具

1. 复制 `examples/add_tool_template.json` 并填写
2. 运行 `python -m src.main add-tool --file your_tool.json`
3. 或直接编辑 `config/coding_tools.yaml`

### 添加新模型/版本

1. 复制 `examples/add_model_template.json`
2. 运行 `python -m src.main add-model --file your_model.json`
3. 或直接编辑 `config/models.yaml` 的 `versions` 列表

### 添加新情报源

编辑 `config/sources.yaml`，添加 RSS 源条目：

```yaml
- id: my-source
  name: 我的信源
  url: "https://example.com/rss"
  region: domestic
  category: media
  language: zh
  enabled: true
  tags: [models]
```

## 当前追踪范围

### 国际模型
OpenAI (GPT-5, o3, Codex) · Anthropic (Claude 4.6) · Google (Gemini 2.5) · Cursor Composer

### 国内模型
DeepSeek · 通义千问 · GLM · Kimi · 豆包 · 文心 · 混元 · MiniMax

### 国际编程工具
Cursor · OpenAI Codex · Claude Code · GitHub Copilot · Windsurf

### 国内编程工具
Trae · 通义灵码 · CodeGeeX · Comate(文心快码) · CodeFuse · MarsCode · iFlyCode

## 报告输出

- 日报: `data/daily/YYYY-MM-DD.md`
- 周报: `data/weekly/YYYY-MM-DD.md`
- 原始数据: `data/raw/YYYY-MM-DD.json`

## 后续增强方向

- [ ] 接入 LLM API 自动生成摘要与洞察
- [ ] Web Dashboard 可视化
- [ ] 邮件/Telegram/飞书推送
- [ ] GitHub Trending / Hacker News 采集
- [ ] 模型 Benchmark 数据自动更新 (SWE-bench, HumanEval)
