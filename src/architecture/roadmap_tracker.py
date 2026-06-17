"""路线图与风险台账读取。"""

from __future__ import annotations

from typing import Any

from src.config_loader import load_yaml


class RoadmapTracker:
    def __init__(self) -> None:
        architecture = load_yaml("enterprise_architecture.yaml")
        self.roadmap = architecture.get("roadmap", [])
        self.risks = load_yaml("risk_register.yaml").get("risks", [])

    def milestone_summary(self) -> dict[str, Any]:
        acceptance_count = sum(len(phase.get("acceptance", [])) for phase in self.roadmap)
        return {
            "phase_count": len(self.roadmap),
            "acceptance_count": acceptance_count,
            "high_risk_count": sum(1 for risk in self.risks if risk.get("level") == "high"),
        }

    def to_markdown(self) -> str:
        lines = [
            "## 路线图与风险控制",
            "",
        ]
        for phase in self.roadmap:
            lines.append(f"### {phase.get('phase')} ({phase.get('timeline')})")
            for goal in phase.get("goals", []):
                lines.append(f"- 目标: {goal}")
            for acceptance in phase.get("acceptance", []):
                lines.append(f"- 验收: {acceptance}")
            lines.append("")

        lines.append("## 风险台账")
        lines.append("")
        for risk in self.risks:
            lines.append(f"- [{risk.get('level')}] {risk.get('title')}: {risk.get('impact')}")
            for action in risk.get("mitigation", []):
                lines.append(f"  - 缓解: {action}")
        lines.append("")
        return "\n".join(lines)
