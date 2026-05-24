"""AI 模型追踪与分析"""

from __future__ import annotations

from typing import Any

from src.config_loader import load_yaml


class ModelTracker:
    def __init__(self) -> None:
        self.config = load_yaml("models.yaml")
        self.models: list[dict[str, Any]] = self.config.get("models", [])

    def list_models(self, region: str | None = None) -> list[dict[str, Any]]:
        if region:
            return [m for m in self.models if m.get("region") == region]
        return self.models

    def get_model(self, model_id: str) -> dict[str, Any] | None:
        for m in self.models:
            if m["id"] == model_id:
                return m
        return None

    def get_latest_versions(self) -> list[dict[str, Any]]:
        result = []
        for m in self.models:
            latest = m.get("latest_version", "")
            version_info = next(
                (v for v in m.get("versions", []) if v["version"] == latest),
                m.get("versions", [{}])[0] if m.get("versions") else {},
            )
            result.append({
                "id": m["id"],
                "vendor": m["vendor"],
                "family": m.get("family", ""),
                "region": m.get("region", ""),
                "latest_version": latest,
                "coding_score": version_info.get("coding_score", 0),
                "context_window": version_info.get("context_window", 0),
                "modalities": version_info.get("modalities", []),
                "notes": version_info.get("notes", ""),
                "domestic_access": m.get("domestic_access", []),
                "tags": m.get("tags", []),
            })
        result.sort(key=lambda x: x["coding_score"], reverse=True)
        return result

    def get_domestic_landscape(self) -> dict[str, Any]:
        domestic = self.list_models("domestic")
        return {
            "count": len(domestic),
            "vendors": list({m["vendor"] for m in domestic}),
            "top_coding": sorted(
                domestic,
                key=lambda m: max(
                    (v.get("coding_score", 0) for v in m.get("versions", [])),
                    default=0,
                ),
                reverse=True,
            )[:5],
            "models": domestic,
        }

    def add_model(self, model: dict[str, Any]) -> None:
        existing = self.get_model(model["id"])
        if existing:
            raise ValueError(f"模型 ID 已存在: {model['id']}")
        self.models.append(model)
        self.config["models"] = self.models
        from src.config_loader import save_yaml
        save_yaml("models.yaml", self.config)

    def add_version(self, model_id: str, version: dict[str, Any]) -> None:
        model = self.get_model(model_id)
        if not model:
            raise ValueError(f"模型不存在: {model_id}")
        model["versions"].insert(0, version)
        model["latest_version"] = version["version"]
        from src.config_loader import save_yaml
        save_yaml("models.yaml", self.config)

    def format_summary_table(self) -> str:
        lines = ["| 厂商 | 模型 | 最新版本 | 编程评分 | 国内访问 |", "|------|------|----------|----------|----------|"]
        for m in self.get_latest_versions():
            access = "✅ 直连" if "direct" in m.get("domestic_access", []) else "⚠️ 需代理"
            if m["region"] == "domestic":
                access = "✅ 国内"
            lines.append(
                f"| {m['vendor']} | {m['id']} | {m['latest_version']} | {m['coding_score']} | {access} |"
            )
        return "\n".join(lines)
