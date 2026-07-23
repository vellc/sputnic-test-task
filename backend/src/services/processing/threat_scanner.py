from dataclasses import dataclass
from pathlib import Path

from src.config import Settings
from src.models import StoredFile


@dataclass(frozen=True)
class ThreatScanResult:
    scan_status: str
    scan_details: str
    requires_attention: bool


class ThreatScanner:
    def __init__(self, settings: Settings) -> None:
        self._suspicious_extensions = settings.suspicious_extensions
        self._max_clean_size = settings.max_clean_file_size_bytes
        self._pdf_allowed_mimes = settings.pdf_allowed_mime_types

    def scan(self, file_item: StoredFile) -> ThreatScanResult:
        reasons = self._collect_reasons(file_item)
        if reasons:
            return ThreatScanResult(
                scan_status="suspicious",
                scan_details=", ".join(reasons),
                requires_attention=True,
            )
        return ThreatScanResult(
            scan_status="clean",
            scan_details="no threats found",
            requires_attention=False,
        )

    def _collect_reasons(self, file_item: StoredFile) -> list[str]:
        reasons: list[str] = []
        extension = Path(file_item.original_name).suffix.lower()

        if extension in self._suspicious_extensions:
            reasons.append(f"suspicious extension {extension}")

        if file_item.size > self._max_clean_size:
            reasons.append("file is larger than 10 MB")

        if extension == ".pdf" and file_item.mime_type not in self._pdf_allowed_mimes:
            reasons.append("pdf extension does not match mime type")

        return reasons
