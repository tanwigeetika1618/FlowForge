"""Tests for pattern store."""

import tempfile
from pathlib import Path

from flowforge.pattern import Pattern
from flowforge.store import PatternStore


def _make_store() -> PatternStore:
    tmpdir = Path(tempfile.mkdtemp()) / "patterns"
    return PatternStore(tmpdir)


def test_save_and_get():
    store = _make_store()
    p = Pattern(
        id="store-1",
        title="Store test",
        trigger_type="ci_failure",
        log_pattern="error xyz",
        cause="xyz happened",
        fix_description="fix xyz",
    )
    store.save(p)
    assert store.count() == 1

    retrieved = store.get("store-1")
    assert retrieved is not None
    assert retrieved.title == "Store test"


def test_search():
    store = _make_store()
    store.save(Pattern(
        id="s1", title="OpenAPI drift", trigger_type="ci_failure",
        log_pattern="MISSING from openapi", cause="route missing",
        fix_description="update spec", tags=["openapi"],
    ))
    store.save(Pattern(
        id="s2", title="Lint error", trigger_type="lint_error",
        log_pattern="no-unused-vars", cause="unused import",
        fix_description="remove import", tags=["eslint"],
    ))

    results = store.search("openapi")
    assert len(results) == 1
    assert results[0].id == "s1"

    results = store.search("eslint")
    assert len(results) == 1
    assert results[0].id == "s2"

    results = store.search("nonexistent")
    assert len(results) == 0


def test_delete():
    store = _make_store()
    store.save(Pattern(
        id="del-1", title="Deletable", trigger_type="ci_failure",
        log_pattern="x", cause="y", fix_description="z",
    ))
    assert store.count() == 1
    assert store.delete("del-1") is True
    assert store.count() == 0
    assert store.delete("del-1") is False


def test_reload():
    tmpdir = Path(tempfile.mkdtemp()) / "patterns"
    store1 = PatternStore(tmpdir)
    store1.save(Pattern(
        id="reload-1", title="Reload", trigger_type="ci_failure",
        log_pattern="x", cause="y", fix_description="z",
    ))

    store2 = PatternStore(tmpdir)
    assert store2.count() == 1
    assert store2.get("reload-1") is not None
