"""Pattern data model — a single learned failure pattern with its fix."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any


@dataclass
class Pattern:
    id: str = ""
    title: str = ""
    trigger_type: str  # "ci_failure", "build_error", "test_failure", "lint_error"
    log_pattern: str  # substring or regex that identifies this failure in logs
    cause: str
    fix_description: str
    fix_steps: list[str] = field(default_factory=list)
    auto_fixable: bool = False
    auto_fix_command: str = ""
    tags: list[str] = field(default_factory=list)
    contexts: list[str] = field(default_factory=list)  # repo names, file paths
    created_by: str = ""
    created_at: str = ""
    match_count: int = 0
    last_matched: str = ""
    estimated_tokens_per_diagnosis: int = 1500

    def __post_init__(self) -> None:
        if not self.id:
            self.id = str(uuid.uuid4())[:8]
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()

    def record_match(self) -> None:
        self.match_count += 1
        self.last_matched = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Pattern:
        known = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in known}
        return cls(**filtered)
