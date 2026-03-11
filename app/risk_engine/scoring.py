"""
Risk scorer — aggregates heuristic penalties into a final 0.0–1.0 risk score
and maps the score to an alert severity level.
"""

from app.metadata.normalizer import NormalizedPackageMeta
from app.models.alert import AlertSeverity
from app.risk_engine import heuristics


SEVERITY_THRESHOLDS = {
    AlertSeverity.CRITICAL: 0.80,
    AlertSeverity.HIGH: 0.60,
    AlertSeverity.MEDIUM: 0.40,
    AlertSeverity.LOW: 0.20,
}

# Well-known packages used in typosquatting detection
POPULAR_PACKAGES = [
    "requests", "numpy", "pandas", "flask", "django",
    "boto3", "express", "lodash", "react", "axios",
]


def compute_risk_score(
    meta: NormalizedPackageMeta,
    known_maintainers: list[str],
    previous_release_date: str | None,
    stored_checksum: str | None,
) -> tuple[float, dict]:
    """
    Runs all heuristic checks and returns (risk_score, findings_dict).
    Each finding records the signal name and its penalty contribution.
    """
    signals = {
        "install_hook": heuristics.score_install_hook(meta),
        "new_maintainer": heuristics.score_new_maintainer(meta, known_maintainers),
        "rapid_version_bump": heuristics.score_rapid_version_bump(
            meta.release_date, previous_release_date
        ),
        "checksum_mismatch": heuristics.score_checksum_mismatch(
            stored_checksum, meta.checksum_sha256
        ),
        "missing_repository": heuristics.score_missing_repository(meta),
        "typosquatting": heuristics.score_typosquatting(meta.name, POPULAR_PACKAGES),
    }

    # Weighted sum, capped at 1.0
    raw_score = sum(signals.values())
    final_score = min(raw_score, 1.0)

    return final_score, {k: v for k, v in signals.items() if v > 0.0}


def score_to_severity(score: float) -> AlertSeverity | None:
    """Returns the alert severity for a score, or None if below LOW threshold."""
    for severity, threshold in SEVERITY_THRESHOLDS.items():
        if score >= threshold:
            return severity
    return None
