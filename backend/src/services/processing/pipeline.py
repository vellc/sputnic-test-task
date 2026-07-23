import asyncio
from pathlib import Path

from src.models import StoredFile
from src.repositories.alerts import AlertRepository
from src.repositories.files import FileRepository
from src.services.processing.alert_builder import AlertBuilder
from src.services.processing.metadata_extractor import MetadataExtractor
from src.services.processing.threat_scanner import ThreatScanner
from src.services.storage import StorageService


class FileProcessingPipeline:

    def __init__(
        self,
        files: FileRepository,
        alerts: AlertRepository,
        storage: StorageService,
        threat_scanner: ThreatScanner,
        metadata_extractor: MetadataExtractor,
        alert_builder: AlertBuilder,
    ) -> None:
        self._files = files
        self._alerts = alerts
        self._storage = storage
        self._threat_scanner = threat_scanner
        self._metadata_extractor = metadata_extractor
        self._alert_builder = alert_builder

    async def process(self, file_id: str) -> None:
        file_item = await self._files.get_by_id(file_id)
        if file_item is None:
            return

        self._apply_threat_scan(file_item)
        await self._apply_metadata(file_item)

        alert = self._alert_builder.build(file_item)
        self._alerts.stage(alert)
        await self._files.commit()

    def _apply_threat_scan(self, file_item: StoredFile) -> None:
        file_item.processing_status = "processing"
        result = self._threat_scanner.scan(file_item)
        file_item.scan_status = result.scan_status
        file_item.scan_details = result.scan_details
        file_item.requires_attention = result.requires_attention

    async def _apply_metadata(self, file_item: StoredFile) -> None:
        stored_path = self._storage.path_for(file_item.stored_name)
        extractor = self._metadata_extractor

        metadata = await asyncio.to_thread(
            self._extract_metadata_or_none,
            stored_path,
            file_item.original_name,
            file_item.mime_type,
            file_item.size,
            extractor,
        )

        if metadata is None:
            file_item.processing_status = "failed"
            file_item.scan_status = file_item.scan_status or "failed"
            file_item.scan_details = "stored file not found during metadata extraction"
            return

        file_item.metadata_json = metadata
        file_item.processing_status = "processed"

    @staticmethod
    def _extract_metadata_or_none(
        stored_path: Path,
        original_name: str,
        mime_type: str,
        size: int,
        extractor: MetadataExtractor,
    ) -> dict | None:
        if not stored_path.exists():
            return None
        return extractor.extract(
            stored_path,
            original_name=original_name,
            mime_type=mime_type,
            size=size,
        )
