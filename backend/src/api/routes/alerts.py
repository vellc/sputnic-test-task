from fastapi import APIRouter, Depends

from src.api.deps import get_alert_service
from src.schemas import AlertItem
from src.services.alerts import AlertService

router = APIRouter(tags=["alerts"])


@router.get("/alerts", response_model=list[AlertItem])
async def list_alerts_view(
    alert_service: AlertService = Depends(get_alert_service),
) -> list[AlertItem]:
    return await alert_service.list_alerts()
