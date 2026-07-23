import mimetypes
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from src.domain.exceptions import NotFoundError
from src.models import StoredFile
from src.repositories.alerts import AlertRepository
from src.repositories.files import FileRepository
from src.services.storage import StorageService


class FileService:
    def __init__(
        self,
        files: FileRepository,
        alerts: AlertRepository,
        storage: StorageService,
    ) -> None:
        self._files = files
        self._alerts = alerts
        self._storage = storage

    async def list_files(self) -> list[StoredFile]:
        return await self._files.list_all()

    async def get_file(self, file_id: str) -> StoredFile:
        file_item = await self._files.get_by_id(file_id)
        if file_item is None:
            raise NotFoundError("File not found")
        return file_item

    async def get_download(self, file_id: str) -> tuple[StoredFile, Path]:
        file_item = await self.get_file(file_id)
        stored_path = self._storage.path_for(file_item.stored_name)
        if not stored_path.exists():
            raise NotFoundError("Stored file not found")
        return file_item, stored_path

    async def create_file(self, title: str, upload_file: UploadFile) -> StoredFile:
        file_id = str(uuid4())
        suffix = Path(upload_file.filename or "").suffix
        stored_name = f"{file_id}{suffix}"

        size = await self._storage.save_upload(upload_file, stored_name)

        file_item = StoredFile(
            id=file_id,
            title=title,
            original_name=upload_file.filename or stored_name,
            stored_name=stored_name,
            mime_type=(
                upload_file.content_type
                or mimetypes.guess_type(stored_name)[0]
                or "application/octet-stream"
            ),
            size=size,
            processing_status="uploaded",
        )
        return await self._files.add(file_item)

    async def update_file(self, file_id: str, title: str) -> StoredFile:
        file_item = await self.get_file(file_id)
        file_item.title = title
        return await self._files.save(file_item)

    async def delete_file(self, file_id: str) -> None:
        file_item = await self.get_file(file_id)
        self._storage.delete(file_item.stored_name)
        await self._alerts.delete_by_file_id(file_id)
        await self._files.delete(file_item)
