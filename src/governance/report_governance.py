"""企业报告治理：模板、审批与分发策略。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from src.config_loader import load_yaml


@dataclass(frozen=True)
class GovernanceDecision:
    report_type: str
    template_version: str
    approval_required: bool
    approver_role: str
    distribution_channels: list[str]
    retention_days: int


class ReportGovernance:
    def __init__(self) -> None:
        self.config = load_yaml("report_governance.yaml")
        self.templates = self.config.get("templates", {})
        self.policies = self.config.get("policies", {})
        self.distribution = self.config.get("distribution", {})

    def resolve(self, report_type: str, risk_level: str = "normal") -> GovernanceDecision:
        template = self.templates.get(report_type, {})
        policy = self.policies.get(report_type, {})
        retention = int(policy.get("retention_days", 365))
        approval_required = bool(policy.get("approval_required", False))

        if risk_level == "high":
            approval_required = True

        return GovernanceDecision(
            report_type=report_type,
            template_version=template.get("version", "v1"),
            approval_required=approval_required,
            approver_role=policy.get("approver_role", "report_owner"),
            distribution_channels=self.distribution.get(report_type, ["portal"]),
            retention_days=retention,
        )

    def build_report_metadata(
        self,
        report_type: str,
        risk_level: str = "normal",
        generated_by: str = "system",
    ) -> dict[str, Any]:
        decision = self.resolve(report_type, risk_level)
        return {
            "report_type": decision.report_type,
            "template_version": decision.template_version,
            "approval_required": decision.approval_required,
            "approver_role": decision.approver_role,
            "distribution_channels": decision.distribution_channels,
            "retention_days": decision.retention_days,
            "risk_level": risk_level,
            "generated_by": generated_by,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    def governance_markdown(self, report_type: str, risk_level: str = "normal") -> str:
        meta = self.build_report_metadata(report_type, risk_level)
        lines = [
            "## 报告治理信息",
            "",
            f"- 报告类型: {meta['report_type']}",
            f"- 模板版本: {meta['template_version']}",
            f"- 风险等级: {meta['risk_level']}",
            f"- 是否需要审批: {'是' if meta['approval_required'] else '否'}",
            f"- 审批角色: {meta['approver_role']}",
            f"- 分发渠道: {', '.join(meta['distribution_channels'])}",
            f"- 保留周期(天): {meta['retention_days']}",
            "",
        ]
        return "\n".join(lines)
