"""FlowForge configuration."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _resolve(env_key: str, default: str) -> Path:
    return Path(os.getenv(env_key, default)).expanduser().resolve()


PATTERNS_DIR: Path = _resolve("FLOWFORGE_PATTERNS_DIR", "./patterns")
METRICS_FILE: Path = _resolve("FLOWFORGE_METRICS_FILE", "./flowforge_metrics.yaml")
ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
AI_MODEL: str = os.getenv("FLOWFORGE_AI_MODEL", "claude-sonnet-4-20250514")
SIMILARITY_THRESHOLD: float = float(os.getenv("FLOWFORGE_SIMILARITY_THRESHOLD", "0.6"))
