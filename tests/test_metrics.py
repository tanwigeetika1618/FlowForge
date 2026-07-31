"""Tests for metrics tracking."""

import tempfile
from pathlib import Path

from flowforge.metrics import MetricsTracker


def _make_tracker() -> MetricsTracker:
    tmpdir = Path(tempfile.mkdtemp())
    return MetricsTracker(tmpdir / "metrics.yaml")


def test_record_match():
    t = _make_tracker()
    t.record_match(tokens_saved=1500)
    s = t.summary()
    assert s["failures_seen"] == 1
    assert s["patterns_matched"] == 1
    assert s["tokens_saved"] == 1500
    assert s["tokens_used"] == 0


def test_record_new_diagnosis():
    t = _make_tracker()
    t.record_new_diagnosis(tokens_used=2000)
    s = t.summary()
    assert s["failures_seen"] == 1
    assert s["new_diagnoses"] == 1
    assert s["tokens_used"] == 2000
    assert s["tokens_saved"] == 0


def test_match_rate():
    t = _make_tracker()
    t.record_match(tokens_saved=1500)
    t.record_match(tokens_saved=1500)
    t.record_new_diagnosis(tokens_used=2000)
    s = t.summary()
    assert s["match_rate"] == "66.7%"
    assert s["net_token_savings"] == 1000  # 3000 saved - 2000 used


def test_persistence():
    tmpdir = Path(tempfile.mkdtemp())
    path = tmpdir / "metrics.yaml"

    t1 = MetricsTracker(path)
    t1.record_match(tokens_saved=1500)
    t1.record_new_diagnosis(tokens_used=2000)

    t2 = MetricsTracker(path)
    s = t2.summary()
    assert s["failures_seen"] == 2
    assert s["patterns_matched"] == 1
    assert s["tokens_saved"] == 1500
