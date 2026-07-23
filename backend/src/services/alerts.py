from src.models import Alert
from src.repositories.alerts import AlertRepository


class AlertService:
    def __init__(self, alerts: AlertRepository) -> None:
        self._alerts = alerts

    async def list_alerts(self) -> list[Alert]:
        return await self._alerts.list_all()
