"""Pattern matcher — find known patterns in CI failure logs."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .pattern import Pattern
from .store import PatternStore


@dataclass
class MatchResult:
    pattern: Pattern
    confidence: float  # 0.0–1.0
    matched_line: str  # the log line that triggered the match


class PatternMatcher:
    def __init__(self, store: PatternStore, threshold: float = 0.6) -> None:
        self.store = store
        self.threshold = threshold

    def match(self, log_text: str) -> list[MatchResult]:
        """Find all patterns that match the given log output."""
        results: list[MatchResult] = []
        log_lower = log_text.lower()
        log_lines = log_text.splitlines()

        for pattern in self.store.all():
            result = self._check_pattern(pattern, log_lower, log_lines)
            if result and result.confidence >= self.threshold:
                results.append(result)

        results.sort(key=lambda r: r.confidence, reverse=True)
        return results

    def best_match(self, log_text: str) -> MatchResult | None:
        matches = self.match(log_text)
        return matches[0] if matches else None

    def _check_pattern(
        self, pattern: Pattern, log_lower: str, log_lines: list[str]
    ) -> MatchResult | None:
        trigger = pattern.log_pattern.strip()
        if not trigger:
            return None

        try:
            regex = re.compile(trigger, re.IGNORECASE)
            for line in log_lines:
                if regex.search(line):
                    return MatchResult(
                        pattern=pattern,
                        confidence=0.95,
                        matched_line=line.strip(),
                    )
        except re.error:
            pass

        trigger_lower = trigger.lower()
        if trigger_lower in log_lower:
            matched_line = ""
            for line in log_lines:
                if trigger_lower in line.lower():
                    matched_line = line.strip()
                    break
            return MatchResult(
                pattern=pattern,
                confidence=0.85,
                matched_line=matched_line,
            )

        words = trigger_lower.split()
        if len(words) >= 3:
            word_hits = sum(1 for w in words if w in log_lower)
            ratio = word_hits / len(words)
            if ratio >= 0.7:
                return MatchResult(
                    pattern=pattern,
                    confidence=round(ratio * 0.8, 2),
                    matched_line="(partial word match)",
                )

        return None
