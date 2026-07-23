from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Alert


class AlertRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[Alert]:
        result = await self._session.execute(
            select(Alert).order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())

    def stage(self, alert: Alert) -> None:
        self._session.add(alert)

    async def add(self, alert: Alert) -> Alert:
        self.stage(alert)
        await self._session.commit()
        await self._session.refresh(alert)
        return alert

    async def delete_by_file_id(self, file_id: str) -> None:
        await self._session.execute(delete(Alert).where(Alert.file_id == file_id))
