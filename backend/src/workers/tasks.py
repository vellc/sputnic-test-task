from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings, get_settings
from src.db.session import get_session_factory
from src.repositories.alerts import AlertRepository
from src.repositories.files import FileRepository
from src.services.processing.alert_builder import AlertBuilder
from src.services.processing.metadata_extractor import MetadataExtractor
from src.services.processing.pipeline import FileProcessingPipeline
from src.services.processing.threat_scanner import ThreatScanner
from src.services.storage import StorageService
from src.workers.celery_app import celery_app
from src.workers.loop import run_in_worker_loop


@lru_cache
def _stateless_deps() -> tuple[StorageService, ThreatScanner, MetadataExtractor, AlertBuilder]:
    """Reuse pure helpers across tasks — only repositories need a fresh session."""
    settings: Settings = get_settings()
    return (
        StorageService(settings),
        ThreatScanner(settings),
        MetadataExtractor(),
        AlertBuilder(),
    )


def _build_pipeline(session: AsyncSession) -> FileProcessingPipeline:
    storage, threat_scanner, metadata_extractor, alert_builder = _stateless_deps()
    return FileProcessingPipeline(
        files=FileRepository(session),
        alerts=AlertRepository(session),
        storage=storage,
        threat_scanner=threat_scanner,
        metadata_extractor=metadata_extractor,
        alert_builder=alert_builder,
    )


async def _process_file(file_id: str) -> None:
    session_factory = get_session_factory()
    async with session_factory() as session:
        pipeline = _build_pipeline(session)
        await pipeline.process(file_id)


@celery_app.task(name="src.tasks.scan_file_for_threats", ignore_result=True)
def process_file(file_id: str) -> None:
    run_in_worker_loop(_process_file(file_id))


def enqueue_file_processing(file_id: str) -> None:
    process_file.delay(file_id)

scan_file_for_threats = process_file
