"""日报生成器"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from src.analyzers.model_tracker import ModelTracker
from src.analyzers.tool_comparator import ToolComparator
from src.architecture.domain_registry import DomainRegistry
from src.config_loader import get_settings
from src.governance.report_governance import ReportGovernance
from src.storage.database import Storage


class DailyReportGenerator:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.storage = Storage()
        self.model_tracker = ModelTracker()
        self.tool_comparator = ToolComparator()
        self.domain_registry = DomainRegistry()
        self.report_governance = ReportGovernance()

    def generate(self, report_date: date | None = None) -> str:
        report_date = report_date or date.today()
        items = self.storage.get_raw_items(days=1)

        model_items = [i for i in items if "models" in i.get("categories", [])]
        tool_items = [i for i in items if "coding_tools" in i.get("categories", [])]
        domestic_items = [i for i in items if i.get("region") == "domestic"]
        intl_items = [i for i in items if i.get("region") == "international"]
        headline_items = [i for i in items if "error" not in i.get("categories", [])]

        title = self.settings.get("reports", {}).get("daily", {}).get("title", "AI 情报日报")

        sections = [
            f"# {title}",
            f"",
            f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')} | 采集条目: {len(items)}",
            f"",
            self._section_headlines(headline_items[:15]),
            self._section_model_updates(model_items),
            self._section_tool_updates(tool_items),
            self._section_domestic(domestic_items[:8]),
            self._section_international(intl_items[:8]),
            self._section_accuracy(items),
            self.report_governance.governance_markdown("daily"),
            self._section_model_landscape(),
            self._section_tool_snapshot(),
            self._section_architecture_baseline(),
        ]

        return "\n".join(sections)

    def _section_headlines(self, items: list[dict[str, Any]]) -> str:
        lines = ["## 📰 今日要闻", ""]
        if not items:
            lines.append("_暂无采集数据，请先运行 `python -m src.main collect`_")
            lines.append("")
            return "\n".join(lines)
        for i, item in enumerate(items, 1):
            region = "🇨🇳" if item.get("region") == "domestic" else "🌍"
            lines.append(f"{i}. {region} **[{item['source_name']}]** [{item['title']}]({item['link']})")
            if item.get("summary"):
                lines.append(f"   > {item['summary'][:120]}...")
        lines.append("")
        return "\n".join(lines)

    def _section_accuracy(self, items: list[dict[str, Any]]) -> str:
        lines = ["## ✅ 准确性与可追溯性", ""]
        if not items:
            lines.append("_暂无可评估数据_")
            lines.append("")
            return "\n".join(lines)

        scored = [i for i in items if i.get("accuracy")]
        if not scored:
            lines.append("_当前数据未包含准确性链路字段_")
            lines.append("")
            return "\n".join(lines)

        avg_score = sum(i["accuracy"].get("final_score", 0) for i in scored) / len(scored)
        review_count = sum(1 for i in scored if i["accuracy"].get("review_required"))
        lines.append(f"- 平均可信分: **{avg_score:.2f}**")
        lines.append(f"- 需人工复核条目: **{review_count} / {len(scored)}**")
        lines.append("- 报告结论支持 trace_id 回溯到源数据与评估记录")
        lines.append("")
        return "\n".join(lines)

    def _section_model_updates(self, items: list[dict[str, Any]]) -> str:
        lines = ["## 🤖 模型动态", ""]
        if not items:
            lines.append("_今日暂无模型相关新闻_")
        else:
            for item in items[:5]:
                lines.append(f"- [{item['title']}]({item['link']}) — _{item['source_name']}_")
        lines.append("")
        return "\n".join(lines)

    def _section_tool_updates(self, items: list[dict[str, Any]]) -> str:
        lines = ["## 🛠 编程工具动态", ""]
        if not items:
            lines.append("_今日暂无编程工具相关新闻_")
        else:
            for item in items[:5]:
                lines.append(f"- [{item['title']}]({item['link']}) — _{item['source_name']}_")
        lines.append("")
        return "\n".join(lines)

    def _section_domestic(self, items: list[dict[str, Any]]) -> str:
        lines = ["## 🇨🇳 国内资讯", ""]
        if not items:
            lines.append("_暂无国内资讯_")
        else:
            for item in items:
                lines.append(f"- [{item['title']}]({item['link']}) — _{item['source_name']}_")
        lines.append("")
        return "\n".join(lines)

    def _section_international(self, items: list[dict[str, Any]]) -> str:
        lines = ["## 🌍 国际资讯", ""]
        if not items:
            lines.append("_暂无国际资讯_")
        else:
            for item in items:
                lines.append(f"- [{item['title']}]({item['link']}) — _{item['source_name']}_")
        lines.append("")
        return "\n".join(lines)

    def _section_model_landscape(self) -> str:
        lines = ["## 📊 模型格局快照", ""]
        lines.append(self.model_tracker.format_summary_table())
        lines.append("")
        return "\n".join(lines)

    def _section_tool_snapshot(self) -> str:
        lines = ["## ⚡ 编程工具速览", ""]
        lines.append(self.tool_comparator.format_comparison_table())
        lines.append("")
        return "\n".join(lines)

    def _section_architecture_baseline(self) -> str:
        summary = self.domain_registry.architecture_summary()
        lines = [
            "## 🧱 企业架构基线",
            "",
            f"- 策略: {summary['strategy']}",
            f"- 规模: {summary['scale_target']}",
            f"- 架构原则: {', '.join(summary['principles'])}",
            "",
        ]
        return "\n".join(lines)

    def run_and_save(self, report_date: date | None = None) -> str:
        content = self.generate(report_date)
        metadata = self.report_governance.build_report_metadata("daily")
        path = self.storage.save_report("daily", content, report_date, metadata)
        return str(path)
