"""本地 JSON 存储"""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from src.config_loader import ensure_data_dirs, get_paths


class Storage:
    def __init__(self) -> None:
        ensure_data_dirs()
        self.paths = get_paths()

    def _today_file(self, subdir: str) -> Path:
        today = date.today().isoformat()
        return self.paths[subdir] / f"{today}.json"

    def save_raw_items(self, items: list[dict[str, Any]]) -> Path:
        path = self._today_file("raw_dir")
        existing = self.load_json(path) or {"date": date.today().isoformat(), "items": []}
        seen = {item["id"] for item in existing.get("items", [])}
        for item in items:
            if item["id"] not in seen:
                existing["items"].append(item)
                seen.add(item["id"])
        existing["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.save_json(path, existing)
        return path

    def get_raw_items(self, days: int = 1) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        raw_dir: Path = self.paths["raw_dir"]
        files = sorted(raw_dir.glob("*.json"), reverse=True)
        for f in files[:days]:
            data = self.load_json(f)
            if data:
                items.extend(data.get("items", []))
        return items

    def save_report(
        self,
        report_type: str,
        content: str,
        report_date: date | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> Path:
        report_date = report_date or date.today()
        subdir = "daily_dir" if report_type == "daily" else "weekly_dir"
        path = self.paths[subdir] / f"{report_date.isoformat()}.md"
        path.write_text(content, encoding="utf-8")
        if metadata:
            metadata_path = self.paths[subdir] / f"{report_date.isoformat()}.meta.json"
            self.save_json(metadata_path, metadata)
        return path

    @staticmethod
    def load_json(path: Path) -> dict[str, Any] | None:
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def save_json(path: Path, data: dict[str, Any]) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
