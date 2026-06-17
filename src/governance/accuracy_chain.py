"""准确性保障链路：可信度评分、冲突检测、可追溯字段。"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class AccuracyResult:
    trust_score: float
    freshness_score: float
    conflict_risk: float
    final_score: float
    review_required: bool
    trace_id: str


class AccuracyChain:
    def __init__(self) -> None:
        self.source_reliability = {
            "vendor_official": 0.95,
            "tool_updates": 0.85,
            "research": 0.8,
            "media": 0.72,
            "community": 0.65,
            "unknown": 0.5,
        }

    def evaluate_item(self, item: dict[str, Any], source_meta: dict[str, Any]) -> AccuracyResult:
        reliability = self.source_reliability.get(source_meta.get("category", "unknown"), 0.5)
        freshness = self._freshness_score(item.get("published_at"))
        conflict_risk = self._conflict_risk(item)
        final = round((reliability * 0.5 + freshness * 0.3 + (1 - conflict_risk) * 0.2), 4)
        review_required = final < 0.7 or conflict_risk > 0.6

        return AccuracyResult(
            trust_score=reliability,
            freshness_score=freshness,
            conflict_risk=conflict_risk,
            final_score=final,
            review_required=review_required,
            trace_id=self._trace_id(item, source_meta),
        )

    def attach_trace(self, item: dict[str, Any], source_meta: dict[str, Any]) -> dict[str, Any]:
        result = self.evaluate_item(item, source_meta)
        with_trace = dict(item)
        with_trace["accuracy"] = {
            "trust_score": result.trust_score,
            "freshness_score": result.freshness_score,
            "conflict_risk": result.conflict_risk,
            "final_score": result.final_score,
            "review_required": result.review_required,
            "trace_id": result.trace_id,
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
            "source_category": source_meta.get("category", "unknown"),
        }
        return with_trace

    @staticmethod
    def _freshness_score(published_at: str | None) -> float:
        if not published_at:
            return 0.5
        try:
            published = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)
            age_hours = (now - published).total_seconds() / 3600
            if age_hours <= 24:
                return 1.0
            if age_hours <= 72:
                return 0.85
            if age_hours <= 168:
                return 0.7
            return 0.45
        except ValueError:
            return 0.5

    @staticmethod
    def _conflict_risk(item: dict[str, Any]) -> float:
        title = item.get("title", "")
        summary = item.get("summary", "")
        text = f"{title} {summary}".lower()
        high_risk_terms = ("rumor", "leak", "未经证实", "传闻", "猜测")
        medium_risk_terms = ("preview", "roadmap", "可能", "预计")
        if any(word in text for word in high_risk_terms):
            return 0.75
        if any(word in text for word in medium_risk_terms):
            return 0.45
        return 0.15

    @staticmethod
    def _trace_id(item: dict[str, Any], source_meta: dict[str, Any]) -> str:
        raw = "|".join(
            [
                item.get("id", ""),
                item.get("source_id", ""),
                item.get("published_at", ""),
                source_meta.get("category", "unknown"),
            ]
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:20]
