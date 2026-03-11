"""
Scan scheduler — uses APScheduler to periodically poll all monitored packages.
Triggered scans feed results into the risk engine and alert pipeline.
"""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

from config.settings import settings
from config.database import SessionLocal
from app.repositories.package_repo import PackageRepository
from app.repositories.scan_result_repo import ScanResultRepository
from app.models.package import Ecosystem
from app.scanner.pypi_scanner import PyPIScanner
from app.scanner.npm_scanner import NpmScanner
from app.risk_engine.analyzer import RiskAnalyzer
from app.utils.logger import get_logger

logger = get_logger(__name__)
scheduler = AsyncIOScheduler()


async def run_scheduled_scans() -> None:
    """Fetch monitored packages and dispatch scans for each one."""
    logger.info("Scheduled scan cycle started.")
    async with SessionLocal() as db:
        pkg_repo = PackageRepository(db)
        packages = await pkg_repo.get_all()

    async with httpx.AsyncClient() as http_client:
        for pkg in packages:
            try:
                scanner = _get_scanner(pkg.ecosystem, http_client)
                if scanner is None:
                    continue
                release = await scanner.fetch_latest_release(pkg.name)
                async with SessionLocal() as db:
                    await RiskAnalyzer(db).analyze(pkg, release)
            except Exception as exc:
                logger.error("Scan failed for %s (%s): %s", pkg.name, pkg.ecosystem, exc)

    logger.info("Scheduled scan cycle complete. Scanned %d packages.", len(packages))


def _get_scanner(ecosystem: Ecosystem, http_client: httpx.AsyncClient):
    if ecosystem == Ecosystem.PYPI:
        return PyPIScanner(http_client)
    if ecosystem == Ecosystem.NPM:
        return NpmScanner(http_client)
    return None


def start_scheduler() -> None:
    scheduler.add_job(
        run_scheduled_scans,
        trigger=IntervalTrigger(minutes=settings.SCAN_INTERVAL_MINUTES),
        id="scheduled_scan",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scan scheduler started (interval: %d min).", settings.SCAN_INTERVAL_MINUTES)
