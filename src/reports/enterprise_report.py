"""企业级架构与治理报告生成。"""

from __future__ import annotations

from datetime import date, datetime

from src.architecture.domain_registry import DomainRegistry
from src.architecture.roadmap_tracker import RoadmapTracker
from src.governance.report_governance import ReportGovernance
from src.storage.database import Storage


class EnterpriseReportGenerator:
    def __init__(self) -> None:
        self.storage = Storage()
        self.domain_registry = DomainRegistry()
        self.roadmap_tracker = RoadmapTracker()
        self.governance = ReportGovernance()

    def generate(self, report_date: date | None = None) -> str:
        report_date = report_date or date.today()
        summary = self.domain_registry.architecture_summary()
        milestone_summary = self.roadmap_tracker.milestone_summary()
        violations = self.domain_registry.validate_cross_domain_access()
        governance = self.governance.governance_markdown("weekly")

        lines = [
            "# 企业级架构治理报告",
            "",
            f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')} | 报告日期: {report_date}",
            "",
            "## 架构总览",
            "",
            f"- 名称: {summary['name']}",
            f"- 策略: {summary['strategy']}",
            f"- 规模: {summary['scale_target']}",
            f"- 原则: {', '.join(summary['principles'])}",
            "",
            "## 领域边界校验",
            "",
        ]
        if not violations:
            lines.append("- 结果: 通过")
        else:
            lines.append(f"- 结果: 不通过（{len(violations)} 个冲突）")
            for issue in violations:
                lines.append(f"  - {issue.from_domain} -> {issue.to_domain}: {issue.reason}")

        lines.append("")
        lines.append(self.domain_registry.as_markdown())
        lines.append("")
        lines.append(governance)
        lines.append("")
        lines.append("## NFR 基线")
        lines.append("")
        nfr = summary["nfr"]
        lines.append(f"- 可用性: core {nfr.get('availability', {}).get('core', '')}")
        lines.append(
            f"- 报告链路可用性: {nfr.get('availability', {}).get('report_generation', '')}"
        )
        lines.append(
            f"- RPO/RTO: {nfr.get('recovery', {}).get('rpo_minutes')} 分钟 / {nfr.get('recovery', {}).get('rto_minutes')} 分钟"
        )
        lines.append(
            f"- 查询性能目标(P95): {nfr.get('performance', {}).get('key_query_p95_ms')} ms"
        )
        lines.append("")
        lines.append("## 路线图执行基线")
        lines.append("")
        lines.append(f"- 阶段数: {milestone_summary['phase_count']}")
        lines.append(f"- 验收项总数: {milestone_summary['acceptance_count']}")
        lines.append(f"- 高风险项数量: {milestone_summary['high_risk_count']}")
        lines.append("")
        lines.append(self.roadmap_tracker.to_markdown())
        lines.append("")
        return "\n".join(lines)

    def run_and_save(self, report_date: date | None = None) -> str:
        content = self.generate(report_date)
        metadata = self.governance.build_report_metadata("weekly", generated_by="enterprise_report")
        path = self.storage.save_report("weekly", content, report_date, metadata)
        return str(path)
