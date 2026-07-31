"""Tests for pattern data model."""

from flowforge.pattern import Pattern


def test_pattern_creation():
    p = Pattern(
        id="test-1",
        title="Test pattern",
        trigger_type="ci_failure",
        log_pattern="error: something broke",
        cause="Something was misconfigured",
        fix_description="Fix the config",
    )
    assert p.id == "test-1"
    assert p.match_count == 0
    assert p.created_at != ""


def test_pattern_auto_id():
    p = Pattern(
        id="",
        title="Auto ID",
        trigger_type="ci_failure",
        log_pattern="fail",
        cause="unknown",
        fix_description="investigate",
    )
    assert len(p.id) == 8


def test_record_match():
    p = Pattern(
        id="test-2",
        title="Match test",
        trigger_type="ci_failure",
        log_pattern="fail",
        cause="x",
        fix_description="y",
    )
    assert p.match_count == 0
    p.record_match()
    assert p.match_count == 1
    assert p.last_matched != ""
    p.record_match()
    assert p.match_count == 2


def test_to_dict_roundtrip():
    p = Pattern(
        id="roundtrip",
        title="Roundtrip",
        trigger_type="test_failure",
        log_pattern="FAIL",
        cause="test broke",
        fix_description="fix test",
        tags=["test", "jest"],
        fix_steps=["step 1", "step 2"],
    )
    d = p.to_dict()
    p2 = Pattern.from_dict(d)
    assert p2.id == p.id
    assert p2.title == p.title
    assert p2.tags == p.tags
    assert p2.fix_steps == p.fix_steps
