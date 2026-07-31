"""Pattern store — load, save, and search patterns from YAML files."""

from __future__ import annotations

from pathlib import Path

import yaml

from .pattern import Pattern


class PatternStore:
    def __init__(self, patterns_dir: Path) -> None:
        self.patterns_dir = patterns_dir
        self.patterns_dir.mkdir(parents=True, exist_ok=True)
        self._patterns: dict[str, Pattern] = {}
        self._load_all()

    def _load_all(self) -> None:
        self._patterns.clear()
        for f in sorted(self.patterns_dir.glob("*.yaml")):
            try:
                data = yaml.safe_load(f.read_text())
                if data:
                    p = Pattern.from_dict(data)
                    self._patterns[p.id] = p
            except Exception:
                continue

    def save(self, pattern: Pattern) -> Path:
        slug = pattern.id
        path = self.patterns_dir / f"{slug}.yaml"
        path.write_text(yaml.dump(pattern.to_dict(), default_flow_style=False, sort_keys=False))
        self._patterns[pattern.id] = pattern
        return path

    def get(self, pattern_id: str) -> Pattern | None:
        return self._patterns.get(pattern_id)

    def delete(self, pattern_id: str) -> bool:
        pattern = self._patterns.pop(pattern_id, None)
        if pattern is None:
            return False
        path = self.patterns_dir / f"{pattern_id}.yaml"
        path.unlink(missing_ok=True)
        return True

    def all(self) -> list[Pattern]:
        return list(self._patterns.values())

    def search(self, query: str) -> list[Pattern]:
        """Keyword search across pattern fields."""
        query_lower = query.lower()
        results = []
        for p in self._patterns.values():
            searchable = " ".join([
                p.title, p.cause, p.fix_description,
                p.log_pattern, " ".join(p.tags),
                " ".join(p.contexts), " ".join(p.fix_steps),
            ]).lower()
            if query_lower in searchable:
                results.append(p)
        return results

    def count(self) -> int:
        return len(self._patterns)

    def reload(self) -> None:
        self._load_all()
