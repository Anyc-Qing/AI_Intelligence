"""AI 编程工具对比分析"""

from __future__ import annotations

from typing import Any

from src.config_loader import load_yaml


class ToolComparator:
    def __init__(self) -> None:
        self.config = load_yaml("coding_tools.yaml")
        self.tools: list[dict[str, Any]] = self.config.get("tools", [])
        self.dimensions = self.config.get("comparison_dimensions", [])

    def list_tools(self, region: str | None = None) -> list[dict[str, Any]]:
        if region:
            return [t for t in self.tools if t.get("region") == region]
        return self.tools

    def get_tool(self, tool_id: str) -> dict[str, Any] | None:
        for t in self.tools:
            if t["id"] == tool_id:
                return t
        return None

    def compute_weighted_score(self, tool: dict[str, Any]) -> float:
        scores = tool.get("score", {})
        total = 0.0
        for dim in self.dimensions:
            dim_id = dim["id"]
            weight = dim.get("weight", 0.25)
            total += scores.get(dim_id, 0) * weight
        return round(total, 1)

    def rank_tools(self, region: str | None = None) -> list[dict[str, Any]]:
        tools = self.list_tools(region)
        ranked = []
        for t in tools:
            ranked.append({
                **t,
                "weighted_score": self.compute_weighted_score(t),
            })
        ranked.sort(key=lambda x: x["weighted_score"], reverse=True)
        return ranked

    def compare_international_vs_domestic(self) -> dict[str, Any]:
        intl = self.rank_tools("international")
        domestic = self.rank_tools("domestic")
        return {
            "international_top3": intl[:3],
            "domestic_top3": domestic[:3],
            "international_avg_agent": round(
                sum(t["score"].get("agent", 0) for t in intl) / max(len(intl), 1), 1
            ),
            "domestic_avg_agent": round(
                sum(t["score"].get("agent", 0) for t in domestic) / max(len(domestic), 1), 1
            ),
            "recommendation": self._generate_recommendation(intl, domestic),
        }

    def _generate_recommendation(self, intl: list, domestic: list) -> str:
        lines = []
        if intl:
            top = intl[0]
            lines.append(
                f"**国际首选**: {top['name']}（综合 {top['weighted_score']} 分）"
                f" — Agent 能力最强，适合有稳定网络环境的开发者。"
            )
        if domestic:
            top = domestic[0]
            lines.append(
                f"**国内首选**: {top['name']}（综合 {top['weighted_score']} 分）"
                f" — 国内直连无障碍，{top.get('pricing', {}).get('notes', '性价比高')}。"
            )
        lines.append(
            "**组合建议**: 国内日常开发用 Trae / 通义灵码，"
            "核心项目配合 Cursor Pro；需要最强 Agent 时可叠加 Claude Code CLI。"
        )
        return "\n".join(lines)

    def add_tool(self, tool: dict[str, Any]) -> None:
        if self.get_tool(tool["id"]):
            raise ValueError(f"工具 ID 已存在: {tool['id']}")
        self.tools.append(tool)
        self.config["tools"] = self.tools
        from src.config_loader import save_yaml
        save_yaml("coding_tools.yaml", self.config)

    def format_comparison_table(self) -> str:
        lines = [
            "| 工具 | 类型 | 区域 | 编程 | Agent | 国内可用 | 综合 |",
            "|------|------|------|------|-------|----------|------|",
        ]
        for t in self.rank_tools():
            s = t.get("score", {})
            region = "🇨🇳" if t.get("region") == "domestic" else "🌍"
            lines.append(
                f"| {t['name']} | {t.get('type', '')} | {region} "
                f"| {s.get('coding', '-')} | {s.get('agent', '-')} "
                f"| {s.get('domestic_usability', '-')} | **{t['weighted_score']}** |"
            )
        return "\n".join(lines)

    def format_detailed_comparison(self, tool_ids: list[str] | None = None) -> str:
        if tool_ids:
            tools = [self.get_tool(tid) for tid in tool_ids]
            tools = [t for t in tools if t]
        else:
            tools = self.rank_tools()[:5]

        sections = []
        for t in tools:
            s = t.get("score", {})
            section = f"### {t['name']} ({t.get('vendor', '')})\n\n"
            section += f"- **类型**: {t.get('type', '')} | **区域**: {t.get('region', '')}\n"
            section += f"- **综合评分**: {self.compute_weighted_score(t)}\n"
            section += f"- **评分**: 编程 {s.get('coding')} | Agent {s.get('agent')} | "
            section += f"国内可用 {s.get('domestic_usability')} | 性价比 {s.get('value')}\n"
            if t.get("key_features"):
                section += f"- **核心功能**: {', '.join(t['key_features'][:5])}\n"
            if t.get("strengths"):
                section += f"- **优势**: {'; '.join(t['strengths'][:3])}\n"
            if t.get("weaknesses"):
                section += f"- **不足**: {'; '.join(t['weaknesses'][:2])}\n"
            access = t.get("domestic_access", {})
            if access:
                section += f"- **国内访问**: {access.get('notes', '')}\n"
            sections.append(section)
        return "\n".join(sections)
