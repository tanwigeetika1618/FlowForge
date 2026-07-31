"""Tests for pattern matcher."""

import tempfile
from pathlib import Path

from flowforge.pattern import Pattern
from flowforge.store import PatternStore
from flowforge.matcher import PatternMatcher


def _setup() -> tuple[PatternStore, PatternMatcher]:
    tmpdir = Path(tempfile.mkdtemp()) / "patterns"
    store = PatternStore(tmpdir)
    store.save(Pattern(
        id="openapi-drift",
        title="OpenAPI spec drift",
        trigger_type="ci_failure",
        log_pattern="Routes in code but MISSING from",
        cause="New route added without updating spec",
        fix_description="Update api/openapi.yaml",
        tags=["openapi", "drift"],
    ))
    store.save(Pattern(
        id="unused-imports",
        title="ESLint unused imports",
        trigger_type="lint_error",
        log_pattern="no-unused-vars",
        cause="Unused import",
        fix_description="Remove unused import",
        tags=["eslint", "lint"],
    ))
    matcher = PatternMatcher(store, threshold=0.6)
    return store, matcher


def test_exact_match():
    _, matcher = _setup()
    log = """
    Scanned 1 router file(s): plugins/catalog-backend-module-rhaap/src/router.ts
    
    Routes in code but MISSING from api/openapi.yaml:
      - GET /ansible/superuser/check
    
    Update api/openapi.yaml to match the code (or vice versa).
    """
    result = matcher.best_match(log)
    assert result is not None
    assert result.pattern.id == "openapi-drift"
    assert result.confidence >= 0.85


def test_lint_match():
    _, matcher = _setup()
    log = """
    /src/apis.ts
      14:10  error  'fetchData' is defined but never used  no-unused-vars
    
    1 problem (1 error, 0 warnings)
    """
    result = matcher.best_match(log)
    assert result is not None
    assert result.pattern.id == "unused-imports"


def test_no_match():
    _, matcher = _setup()
    log = "Everything passed successfully. All tests green."
    result = matcher.best_match(log)
    assert result is None


def test_multiple_matches():
    _, matcher = _setup()
    log = """
    Routes in code but MISSING from api/openapi.yaml
    Also found: no-unused-vars error in router.ts
    """
    results = matcher.match(log)
    assert len(results) == 2
    assert results[0].confidence >= results[1].confidence
