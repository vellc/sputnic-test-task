from collections.abc import AsyncIterator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings, get_settings
from src.db.session import get_session
from src.repositories.alerts import AlertRepository
from src.repositories.files import FileRepository
from src.services.alerts import AlertService
from src.services.files import FileService
from src.services.storage import StorageService


def get_storage_service(settings: Settings = Depends(get_settings)) -> StorageService:
    return StorageService(settings)


async def get_file_service(
    session: AsyncSession = Depends(get_session),
    storage: StorageService = Depends(get_storage_service),
) -> AsyncIterator[FileService]:
    yield FileService(
        files=FileRepository(session),
        alerts=AlertRepository(session),
        storage=storage,
    )


async def get_alert_service(
    session: AsyncSession = Depends(get_session),
) -> AsyncIterator[AlertService]:
    yield AlertService(alerts=AlertRepository(session))
