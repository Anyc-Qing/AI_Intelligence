"""周报生成器"""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta
from typing import Any

from src.analyzers.model_tracker import ModelTracker
from src.analyzers.tool_comparator import ToolComparator
from src.config_loader import get_settings
from src.storage.database import Storage


class WeeklyReportGenerator:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.storage = Storage()
        self.model_tracker = ModelTracker()
        self.tool_comparator = ToolComparator()
        self.lookback = (
            self.settings.get("reports", {}).get("weekly", {}).get("lookback_days", 7)
        )

    def generate(self, end_date: date | None = None) -> str:
        end_date = end_date or date.today()
        start_date = end_date - timedelta(days=self.lookback - 1)
        items = self.storage.get_raw_items(days=self.lookback)

        title = self.settings.get("reports", {}).get("weekly", {}).get("title", "AI 情报周报")

        sections = [
            f"# {title}",
            f"",
            f"> 周期: {start_date} ~ {end_date} | 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"> 本周采集: {len(items)} 条情报",
            f"",
            self._section_executive_summary(items),
            self._section_trends(items),
            self._section_model_landscape(),
            self._section_domestic_models(),
            self._section_tool_comparison(),
            self._section_top_stories(items),
            self._section_outlook(),
        ]

        return "\n".join(sections)

    def _section_executive_summary(self, items: list[dict[str, Any]]) -> str:
        model_count = sum(1 for i in items if "models" in i.get("categories", []))
        tool_count = sum(1 for i in items if "coding_tools" in i.get("categories", []))
        domestic_count = sum(1 for i in items if i.get("region") == "domestic")

        comparison = self.tool_comparator.compare_international_vs_domestic()
        intl_top = comparison["international_top3"][0]["name"] if comparison["international_top3"] else "N/A"
        domestic_top = comparison["domestic_top3"][0]["name"] if comparison["domestic_top3"] else "N/A"

        lines = [
            "## 📋 本周摘要",
            "",
            f"本周共追踪 **{len(items)}** 条 AI 情报，其中模型相关 **{model_count}** 条、"
            f"编程工具 **{tool_count}** 条、国内资讯 **{domestic_count}** 条。",
            "",
            f"- **国际编程工具榜首**: {intl_top}",
            f"- **国内编程工具榜首**: {domestic_top}",
            f"- **国际 Agent 均分**: {comparison['international_avg_agent']} | "
            f"**国内 Agent 均分**: {comparison['domestic_avg_agent']}",
            "",
            comparison["recommendation"],
            "",
        ]
        return "\n".join(lines)

    def _section_trends(self, items: list[dict[str, Any]]) -> str:
        lines = ["## 📈 趋势分析", ""]

        source_counter = Counter(i["source_name"] for i in items)
        category_counter: Counter[str] = Counter()
        for item in items:
            for cat in item.get("categories", []):
                category_counter[cat] += 1

        lines.append("### 热点分类")
        for cat, count in category_counter.most_common(6):
            lines.append(f"- **{cat}**: {count} 条")
        lines.append("")

        lines.append("### 活跃信源")
        for source, count in source_counter.most_common(5):
            lines.append(f"- {source}: {count} 条")
        lines.append("")

        return "\n".join(lines)

    def _section_model_landscape(self) -> str:
        lines = ["## 🤖 全球模型格局", ""]
        lines.append("### 编程能力 Top 10")
        lines.append("")
        lines.append(self.model_tracker.format_summary_table())
        lines.append("")
        return "\n".join(lines)

    def _section_domestic_models(self) -> str:
        landscape = self.model_tracker.get_domestic_landscape()
        lines = [
            "## 🇨🇳 国内模型生态",
            "",
            f"当前追踪 **{landscape['count']}** 个国内模型，覆盖厂商: "
            f"{', '.join(landscape['vendors'])}",
            "",
            "### 国内编程能力排名",
            "",
        ]
        for i, m in enumerate(landscape["top_coding"], 1):
            latest = m.get("latest_version", "")
            best_score = max(
                (v.get("coding_score", 0) for v in m.get("versions", [])),
                default=0,
            )
            lines.append(f"{i}. **{m['vendor']} {m['id']}** ({latest}) — 编程评分 {best_score}")
        lines.append("")
        return "\n".join(lines)

    def _section_tool_comparison(self) -> str:
        lines = [
            "## 🛠 AI 编程工具深度对比",
            "",
            "### 综合排名",
            "",
            self.tool_comparator.format_comparison_table(),
            "",
            "### 重点工具详解",
            "",
        ]
        focus_ids = ["cursor", "codex", "claude-code", "trae", "tongyi-lingma"]
        lines.append(self.tool_comparator.format_detailed_comparison(focus_ids))
        lines.append("")
        return "\n".join(lines)

    def _section_top_stories(self, items: list[dict[str, Any]]) -> str:
        lines = ["## 🔥 本周必读", ""]
        priority = [
            i for i in items
            if "models" in i.get("categories", []) or "coding_tools" in i.get("categories", [])
        ]
        stories = priority[:10] if priority else items[:10]

        if not stories:
            lines.append("_本周暂无采集数据_")
        else:
            for i, item in enumerate(stories, 1):
                region = "🇨🇳" if item.get("region") == "domestic" else "🌍"
                lines.append(
                    f"{i}. {region} [{item['title']}]({item['link']}) — _{item['source_name']}_"
                )
        lines.append("")
        return "\n".join(lines)

    def _section_outlook(self) -> str:
        lines = [
            "## 🔮 展望与建议",
            "",
            "1. **模型趋势**: 推理模型（o3/R1/T1）与编程专用模型（Codex/Qwen-Coder）持续分化，"
            "Agent 能力成为核心竞争力。",
            "2. **工具趋势**: IDE 集成型（Cursor/Trae）与 CLI Agent 型（Claude Code/Codex）"
            "形成双轨，MCP 协议成为扩展标准。",
            "3. **国内机会**: DeepSeek + Trae/通义灵码组合可覆盖 90% 日常开发场景，"
            "无需依赖海外服务。",
            "4. **行动建议**:",
            "   - 每日运行 `python -m src.main daily` 获取最新情报",
            "   - 关注 `config/models.yaml` 和 `config/coding_tools.yaml` 更新",
            "   - 新工具发布时使用 `python -m src.main add-tool` 快速入库",
            "",
            "---",
            f"*本报告由 AI Intelligence Hub 自动生成 | {datetime.now().strftime('%Y-%m-%d')}*",
        ]
        return "\n".join(lines)

    def run_and_save(self, end_date: date | None = None) -> str:
        content = self.generate(end_date)
        path = self.storage.save_report("weekly", content, end_date)
        return str(path)
