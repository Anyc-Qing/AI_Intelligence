"""领域边界注册与校验。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.config_loader import load_yaml


@dataclass(frozen=True)
class BoundaryViolation:
    from_domain: str
    to_domain: str
    reason: str


class DomainRegistry:
    def __init__(self) -> None:
        self.config = load_yaml("enterprise_architecture.yaml")
        self.domains = self.config.get("domains", {})
        self.rules = self.config.get("data_boundary_rules", {})

    def list_domain_map(self) -> dict[str, list[dict[str, Any]]]:
        return {
            "business": self.domains.get("business", []),
            "intelligence": self.domains.get("intelligence", []),
        }

    def list_domain_ids(self) -> set[str]:
        ids: set[str] = set()
        for group in ("business", "intelligence"):
            for item in self.domains.get(group, []):
                domain_id = item.get("id")
                if domain_id:
                    ids.add(domain_id)
        return ids

    def validate_cross_domain_access(self) -> list[BoundaryViolation]:
        violations: list[BoundaryViolation] = []
        domain_ids = self.list_domain_ids()
        allowed = {
            (rule["from"], rule["to"])
            for rule in self.rules.get("cross_domain_access", [])
        }

        for forbidden in self.rules.get("forbidden_direct_links", []):
            edge = (forbidden.get("from"), forbidden.get("to"))
            if edge in allowed:
                violations.append(
                    BoundaryViolation(
                        from_domain=edge[0],
                        to_domain=edge[1],
                        reason=f"forbidden_edge_marked_as_allowed: {forbidden.get('reason', '')}",
                    )
                )

        for edge in allowed:
            if edge[0] not in domain_ids or edge[1] not in domain_ids:
                violations.append(
                    BoundaryViolation(
                        from_domain=edge[0],
                        to_domain=edge[1],
                        reason="edge_contains_unknown_domain",
                    )
                )

        return violations

    def architecture_summary(self) -> dict[str, Any]:
        arch = self.config.get("architecture", {})
        nfr = self.config.get("nfr_baseline", {})
        roadmap = self.config.get("roadmap", [])
        return {
            "name": arch.get("name", ""),
            "strategy": arch.get("strategy", ""),
            "scale_target": arch.get("scale_target", ""),
            "principles": arch.get("principles", []),
            "nfr": nfr,
            "roadmap_phases": len(roadmap),
        }

    def as_markdown(self) -> str:
        summary = self.architecture_summary()
        lines = [
            "## 企业架构基线",
            "",
            f"- 架构名称: {summary['name']}",
            f"- 部署策略: {summary['strategy']}",
            f"- 规模目标: {summary['scale_target']}",
            f"- 架构原则: {', '.join(summary['principles'])}",
            f"- 演进阶段数: {summary['roadmap_phases']}",
            "",
            "## 域边界",
            "",
        ]

        for group_name in ("business", "intelligence"):
            lines.append(f"### {group_name}")
            for domain in self.domains.get(group_name, []):
                lines.append(f"- {domain['id']}: {domain.get('name', '')}")
                lines.append(
                    f"  - 职责: {', '.join(domain.get('responsibilities', []))}"
                )
                lines.append(f"  - 数据所有权: {', '.join(domain.get('owned_data', []))}")
            lines.append("")

        lines.extend(
            [
                "## 允许的跨域访问",
                "",
            ]
        )
        for edge in self.rules.get("cross_domain_access", []):
            lines.append(
                f"- {edge['from']} -> {edge['to']} ({edge.get('mode', '')}): {edge.get('reason', '')}"
            )

        return "\n".join(lines)
