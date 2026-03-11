"""
Risk analyzer — orchestrates scoring for a single package release and
creates alerts when the risk score exceeds configured thresholds.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.package import Package
from app.scanner.base_scanner import ReleaseInfo
from app.metadata.normalizer import normalize, NormalizedPackageMeta
from app.metadata.parser import parse_pypi_metadata, parse_npm_metadata
from app.repositories.scan_result_repo import ScanResultRepository
from app.repositories.alert_repo import AlertRepository
from app.risk_engine.scoring import compute_risk_score, score_to_severity
from app.utils.logger import get_logger

logger = get_logger(__name__)


class RiskAnalyzer:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._scan_repo = ScanResultRepository(db)
        self._alert_repo = AlertRepository(db)

    async def analyze(self, pkg: Package, release: ReleaseInfo) -> None:
        scan = await self._scan_repo.create(pkg.id, release.version)
        try:
            meta = NormalizedPackageMeta(
                name=release.name,
                ecosystem=release.ecosystem,
                version=release.version,
                author=release.author,
                maintainers=[],
                dependencies=[],
                has_install_hook=False,
                repository_url=release.metadata.get("home_page"),
                release_date=release.release_date,
                checksum_sha256=release.checksum_sha256,
            )

            risk_score, findings = compute_risk_score(
                meta=meta,
                known_maintainers=[],
                previous_release_date=None,
                stored_checksum=None,
            )

            await self._scan_repo.mark_completed(scan.id, risk_score, findings)

            severity = score_to_severity(risk_score)
            if severity is not None:
                triggered = ", ".join(findings.keys())
                await self._alert_repo.create_alert(
                    package_id=pkg.id,
                    version=release.version,
                    severity=severity,
                    risk_score=risk_score,
                    title=f"Suspicious release: {pkg.name} v{release.version}",
                    description=f"Triggered signals: {triggered}. Score: {risk_score:.2f}",
                )
                logger.warning(
                    "ALERT [%s] %s v%s — score=%.2f signals=%s",
                    severity.value, pkg.name, release.version, risk_score, triggered,
                )
        except Exception as exc:
            await self._scan_repo.mark_failed(scan.id, str(exc))
            logger.error("Analysis failed for %s v%s: %s", pkg.name, release.version, exc)
            raise
