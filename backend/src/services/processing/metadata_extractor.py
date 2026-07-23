from pathlib import Path

from src.services.processing.pdf_pages import count_approx_pdf_pages


class MetadataExtractor:
    def extract(self, path: Path, *, original_name: str, mime_type: str, size: int) -> dict:
        metadata: dict = {
            "extension": Path(original_name).suffix.lower(),
            "size_bytes": size,
            "mime_type": mime_type,
        }

        if mime_type.startswith("text/"):
            metadata.update(self._text_stats(path))
        elif mime_type == "application/pdf":
            metadata["approx_page_count"] = count_approx_pdf_pages(path)

        return metadata

    def _text_stats(self, path: Path) -> dict[str, int]:
        content = path.read_text(encoding="utf-8", errors="ignore")
        return {
            "line_count": len(content.splitlines()),
            "char_count": len(content),
        }
