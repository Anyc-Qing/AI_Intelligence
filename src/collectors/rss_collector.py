"""RSS 情报采集器"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from typing import Any

import feedparser
import requests

from src.config_loader import get_settings, load_yaml
from src.governance.accuracy_chain import AccuracyChain


class RSSCollector:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.sources_config = load_yaml("sources.yaml")
        collection = self.settings.get("collection", {})
        self.timeout = collection.get("request_timeout", 15)
        self.user_agent = collection.get("user_agent", "AI-Intelligence-Hub/1.0")
        self.retry_count = collection.get("retry_count", 2)
        self.watch_keywords = self.sources_config.get("watch_keywords", {})
        self.accuracy_chain = AccuracyChain()

    def _fetch_feed(self, url: str) -> feedparser.FeedParserDict | None:
        headers = {"User-Agent": self.user_agent}
        for _ in range(self.retry_count + 1):
            try:
                resp = requests.get(url, headers=headers, timeout=self.timeout)
                resp.raise_for_status()
                return feedparser.parse(resp.content)
            except requests.RequestException:
                continue
        return None

    def _parse_date(self, entry: dict[str, Any]) -> str:
        for key in ("published_parsed", "updated_parsed"):
            parsed = entry.get(key)
            if parsed:
                dt = datetime(*parsed[:6], tzinfo=timezone.utc)
                return dt.isoformat()
        return datetime.now(timezone.utc).isoformat()

    def _item_id(self, source_id: str, link: str, title: str) -> str:
        raw = f"{source_id}|{link}|{title}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def _classify(self, text: str) -> list[str]:
        categories: list[str] = []
        text_lower = text.lower()
        for category, keywords in self.watch_keywords.items():
            for kw in keywords:
                if kw.lower() in text_lower or kw in text:
                    categories.append(category)
                    break
        return categories or ["general"]

    def _match_filter(self, entry: dict[str, Any], source: dict[str, Any]) -> bool:
        keywords = source.get("filter_keywords")
        if not keywords:
            return True
        text = f"{entry.get('title', '')} {entry.get('summary', '')}"
        return any(kw.lower() in text.lower() or kw in text for kw in keywords)

    def collect_all(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        sources = self.sources_config.get("sources", [])
        source_meta_by_id = {source.get("id"): source for source in sources}

        for source in sources:
            if not source.get("enabled", True):
                continue

            feed = self._fetch_feed(source["url"])
            if feed is None:
                items.append({
                    "id": f"error-{source['id']}",
                    "source_id": source["id"],
                    "source_name": source["name"],
                    "title": f"[采集失败] {source['name']}",
                    "link": source["url"],
                    "summary": "RSS 源暂时无法访问，请稍后重试或更新 URL",
                    "published_at": datetime.now(timezone.utc).isoformat(),
                    "region": source.get("region", "unknown"),
                    "categories": ["error"],
                    "tags": source.get("tags", []),
                })
                continue

            max_items = self.settings.get("reports", {}).get("daily", {}).get(
                "max_items_per_source", 10
            )

            for entry in feed.entries[:max_items]:
                if not self._match_filter(entry, source):
                    continue

                title = entry.get("title", "无标题")
                link = entry.get("link", source["url"])
                summary = entry.get("summary", entry.get("description", ""))
                summary = re.sub(r"<[^>]+>", "", summary)[:500]

                text = f"{title} {summary}"
                item = {
                    "id": self._item_id(source["id"], link, title),
                    "source_id": source["id"],
                    "source_name": source["name"],
                    "title": title,
                    "link": link,
                    "summary": summary,
                    "published_at": self._parse_date(entry),
                    "region": source.get("region", "unknown"),
                    "categories": self._classify(text),
                    "tags": source.get("tags", []),
                }
                items.append(item)

        traced_items: list[dict[str, Any]] = []
        for item in items:
            source_meta = source_meta_by_id.get(item.get("source_id"), {})
            traced_items.append(self.accuracy_chain.attach_trace(item, source_meta))

        traced_items.sort(key=lambda x: x["published_at"], reverse=True)
        return traced_items
