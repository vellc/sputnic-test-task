from pathlib import Path

from fastapi import UploadFile

from src.config import Settings
from src.domain.exceptions import EmptyFileError


class StorageService:
    def __init__(self, settings: Settings) -> None:
        self._storage_dir = settings.storage_dir
        self._chunk_size = settings.storage_chunk_size

    def path_for(self, stored_name: str) -> Path:
        return self._storage_dir / stored_name

    def exists(self, stored_name: str) -> bool:
        return self.path_for(stored_name).exists()

    def delete(self, stored_name: str) -> None:
        path = self.path_for(stored_name)
        if path.exists():
            path.unlink()

    async def save_upload(self, upload_file: UploadFile, stored_name: str) -> int:
        path = self.path_for(stored_name)
        size = 0

        try:
            with path.open("wb") as output:
                while True:
                    chunk = await upload_file.read(self._chunk_size)
                    if not chunk:
                        break
                    size += len(chunk)
                    output.write(chunk)
        except Exception:
            path.unlink(missing_ok=True)
            raise

        if size == 0:
            path.unlink(missing_ok=True)
            raise EmptyFileError()

        return size
