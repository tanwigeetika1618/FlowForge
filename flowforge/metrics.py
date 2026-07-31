"""Metrics tracking — prove FlowForge's value with real numbers."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date, datetime, timezone
from pathlib import Path

import yaml


@dataclass
class DailyMetrics:
    date: str
    failures_seen: int = 0
    patterns_matched: int = 0
    new_diagnoses: int = 0
    auto_fixes_applied: int = 0
    tokens_used: int = 0
    tokens_saved: int = 0
    avg_resolution_seconds: float = 0.0


@dataclass
class OverallMetrics:
    total_failures_seen: int = 0
    total_patterns_matched: int = 0
    total_new_diagnoses: int = 0
    total_auto_fixes: int = 0
    total_tokens_used: int = 0
    total_tokens_saved: int = 0
    unique_patterns_count: int = 0
    pattern_match_rate: float = 0.0
    top_patterns: list[dict] = field(default_factory=list)
    daily: list[dict] = field(default_factory=list)


class MetricsTracker:
    def __init__(self, metrics_file: Path) -> None:
        self.metrics_file = metrics_file
        self._data = self._load()

    def _load(self) -> OverallMetrics:
        if self.metrics_file.exists():
            try:
                raw = yaml.safe_load(self.metrics_file.read_text()) or {}
                return OverallMetrics(
                    total_failures_seen=raw.get("total_failures_seen", 0),
                    total_patterns_matched=raw.get("total_patterns_matched", 0),
                    total_new_diagnoses=raw.get("total_new_diagnoses", 0),
                    total_auto_fixes=raw.get("total_auto_fixes", 0),
                    total_tokens_used=raw.get("total_tokens_used", 0),
                    total_tokens_saved=raw.get("total_tokens_saved", 0),
                    unique_patterns_count=raw.get("unique_patterns_count", 0),
                    pattern_match_rate=raw.get("pattern_match_rate", 0.0),
                    top_patterns=raw.get("top_patterns", []),
                    daily=raw.get("daily", []),
                )
            except Exception:
                pass
        return OverallMetrics()

    def _save(self) -> None:
        self.metrics_file.parent.mkdir(parents=True, exist_ok=True)
        self.metrics_file.write_text(
            yaml.dump(asdict(self._data), default_flow_style=False, sort_keys=False)
        )

    def _today_key(self) -> str:
        return date.today().isoformat()

    def _get_or_create_daily(self) -> dict:
        today = self._today_key()
        for entry in self._data.daily:
            if entry.get("date") == today:
                return entry
        entry = {"date": today, "failures_seen": 0, "patterns_matched": 0,
                 "new_diagnoses": 0, "auto_fixes_applied": 0,
                 "tokens_used": 0, "tokens_saved": 0}
        self._data.daily.append(entry)
        if len(self._data.daily) > 90:
            self._data.daily = self._data.daily[-90:]
        return entry

    def record_match(self, tokens_saved: int) -> None:
        self._data.total_failures_seen += 1
        self._data.total_patterns_matched += 1
        self._data.total_tokens_saved += tokens_saved
        self._update_rate()
        daily = self._get_or_create_daily()
        daily["failures_seen"] += 1
        daily["patterns_matched"] += 1
        daily["tokens_saved"] += tokens_saved
        self._save()

    def record_new_diagnosis(self, tokens_used: int) -> None:
        self._data.total_failures_seen += 1
        self._data.total_new_diagnoses += 1
        self._data.total_tokens_used += tokens_used
        self._update_rate()
        daily = self._get_or_create_daily()
        daily["failures_seen"] += 1
        daily["new_diagnoses"] += 1
        daily["tokens_used"] += tokens_used
        self._save()

    def record_auto_fix(self) -> None:
        self._data.total_auto_fixes += 1
        daily = self._get_or_create_daily()
        daily["auto_fixes_applied"] = daily.get("auto_fixes_applied", 0) + 1
        self._save()

    def set_pattern_count(self, count: int) -> None:
        self._data.unique_patterns_count = count
        self._save()

    def update_top_patterns(self, patterns: list[dict]) -> None:
        self._data.top_patterns = sorted(
            patterns, key=lambda p: p.get("match_count", 0), reverse=True
        )[:10]
        self._save()

    def _update_rate(self) -> None:
        total = self._data.total_failures_seen
        if total > 0:
            self._data.pattern_match_rate = round(
                self._data.total_patterns_matched / total * 100, 1
            )

    @property
    def data(self) -> OverallMetrics:
        return self._data

    def summary(self) -> dict:
        return {
            "failures_seen": self._data.total_failures_seen,
            "patterns_matched": self._data.total_patterns_matched,
            "new_diagnoses": self._data.total_new_diagnoses,
            "auto_fixes": self._data.total_auto_fixes,
            "match_rate": f"{self._data.pattern_match_rate}%",
            "tokens_used": self._data.total_tokens_used,
            "tokens_saved": self._data.total_tokens_saved,
            "unique_patterns": self._data.unique_patterns_count,
            "net_token_savings": self._data.total_tokens_saved - self._data.total_tokens_used,
        }
