"""
Unit tests for risk scoring logic — no database required.
"""

import pytest
from app.metadata.normalizer import NormalizedPackageMeta
from app.risk_engine.scoring import compute_risk_score, score_to_severity
from app.models.alert import AlertSeverity


def make_meta(**kwargs) -> NormalizedPackageMeta:
    defaults = dict(
        name="safe-package",
        ecosystem="pypi",
        version="1.0.0",
        author="trusted-author",
        maintainers=["trusted-author"],
        dependencies=[],
        has_install_hook=False,
        repository_url="https://github.com/org/safe-package",
        release_date="2026-03-01T12:00:00",
        checksum_sha256="abc123",
    )
    defaults.update(kwargs)
    return NormalizedPackageMeta(**defaults)


def test_clean_package_scores_zero():
    meta = make_meta()
    score, findings = compute_risk_score(
        meta=meta,
        known_maintainers=["trusted-author"],
        previous_release_date="2026-02-01T12:00:00",
        stored_checksum="abc123",
    )
    assert score == 0.0
    assert findings == {}


def test_install_hook_raises_score():
    meta = make_meta(has_install_hook=True)
    score, findings = compute_risk_score(
        meta=meta,
        known_maintainers=["trusted-author"],
        previous_release_date=None,
        stored_checksum="abc123",
    )
    assert score >= 0.4
    assert "install_hook" in findings


def test_checksum_mismatch_critical_score():
    meta = make_meta(checksum_sha256="malicious-hash")
    score, findings = compute_risk_score(
        meta=meta,
        known_maintainers=["trusted-author"],
        previous_release_date=None,
        stored_checksum="original-hash",
    )
    assert score >= 0.9
    assert "checksum_mismatch" in findings


def test_typosquatting_detected():
    meta = make_meta(name="requestes")  # Typo-squatting "requests"
    score, findings = compute_risk_score(
        meta=meta,
        known_maintainers=[],
        previous_release_date=None,
        stored_checksum=None,
    )
    assert "typosquatting" in findings


def test_severity_mapping():
    assert score_to_severity(0.9) == AlertSeverity.CRITICAL
    assert score_to_severity(0.65) == AlertSeverity.HIGH
    assert score_to_severity(0.45) == AlertSeverity.MEDIUM
    assert score_to_severity(0.25) == AlertSeverity.LOW
    assert score_to_severity(0.05) is None
