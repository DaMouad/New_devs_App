from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Dict, Any
from app.services.cache import get_revenue_summary
from app.core.auth import authenticate_request as get_current_user
from app.models.auth import AuthenticatedUser

router = APIRouter()

@router.get("/dashboard/summary")
async def get_dashboard_summary(
    property_id: str,
    month: int | None = Query(None, ge=1, le=12),
    year: int | None = Query(None, ge=1),
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    tenant_id = current_user.tenant_id

    if not tenant_id:
        raise HTTPException(
            status_code=403,
            detail="Unable to resolve tenant"
        )

    current_date = datetime.now(timezone.utc)
    try:
        revenue_data = await get_revenue_summary(
            property_id,
            tenant_id,
            month or current_date.month,
            year or current_date.year,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Property not found") from exc

    return {
        "property_id": revenue_data["property_id"],
        "total_revenue": revenue_data["total"],
        "currency": revenue_data["currency"],
        "reservations_count": revenue_data["count"]
    }
