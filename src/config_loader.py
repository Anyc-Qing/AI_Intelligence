"""配置加载工具"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"


def load_yaml(name: str) -> dict[str, Any]:
    path = CONFIG_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"配置文件不存在: {path}")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def save_yaml(name: str, data: dict[str, Any]) -> None:
    path = CONFIG_DIR / name
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)


def get_settings() -> dict[str, Any]:
    return load_yaml("settings.yaml")


def get_paths() -> dict[str, Path]:
    settings = get_settings()
    paths = settings.get("paths", {})
    return {key: ROOT_DIR / value for key, value in paths.items()}


def ensure_data_dirs() -> None:
    paths = get_paths()
    for key in ("raw_dir", "daily_dir", "weekly_dir", "archive_dir"):
        if key in paths:
            paths[key].mkdir(parents=True, exist_ok=True)
