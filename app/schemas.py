from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import TenderStatus


class TenderCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None


class TenderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: TenderStatus
    status_label: str
    created_at: datetime
    updated_at: datetime


class StatusUpdate(BaseModel):
    status: TenderStatus
    changed_by: str = Field(..., min_length=1, max_length=255)
    reason: str = Field(..., min_length=1)


class StatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tender_id: int
    old_status: TenderStatus | None
    new_status: TenderStatus
    old_status_label: str | None
    new_status_label: str
    changed_by: str
    reason: str
    changed_at: datetime
