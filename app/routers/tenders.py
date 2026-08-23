from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import STATUS_LABELS, StatusHistory, Tender, TenderStatus
from app.schemas import (
    StatusHistoryResponse,
    StatusUpdate,
    TenderCreate,
    TenderResponse,
)
from app.services.redis_client import publish_status_change

router = APIRouter(prefix="/tenders", tags=["tenders"])


def _to_tender_response(tender: Tender) -> TenderResponse:
    return TenderResponse(
        id=tender.id,
        title=tender.title,
        description=tender.description,
        status=tender.status,
        status_label=STATUS_LABELS[tender.status],
        created_at=tender.created_at,
        updated_at=tender.updated_at,
    )


def _to_history_response(record: StatusHistory) -> StatusHistoryResponse:
    return StatusHistoryResponse(
        id=record.id,
        tender_id=record.tender_id,
        old_status=record.old_status,
        new_status=record.new_status,
        old_status_label=(
            STATUS_LABELS[record.old_status] if record.old_status else None
        ),
        new_status_label=STATUS_LABELS[record.new_status],
        changed_by=record.changed_by,
        reason=record.reason,
        changed_at=record.changed_at,
    )


@router.post("", response_model=TenderResponse, status_code=status.HTTP_201_CREATED)
def create_tender(payload: TenderCreate, db: Session = Depends(get_db)):
    tender = Tender(
        title=payload.title,
        description=payload.description,
        status=TenderStatus.DRAFT,
    )
    db.add(tender)
    db.flush()

    history = StatusHistory(
        tender_id=tender.id,
        old_status=None,
        new_status=TenderStatus.DRAFT,
        changed_by="system",
        reason="Тендер создан",
    )
    db.add(history)
    db.commit()
    db.refresh(tender)
    return _to_tender_response(tender)


@router.get("/{tender_id}", response_model=TenderResponse)
def get_tender(tender_id: int, db: Session = Depends(get_db)):
    tender = db.get(Tender, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Тендер не найден")
    return _to_tender_response(tender)


@router.patch("/{tender_id}/status", response_model=TenderResponse)
def update_tender_status(
    tender_id: int, payload: StatusUpdate, db: Session = Depends(get_db)
):
    tender = db.get(Tender, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Тендер не найден")

    if tender.status == payload.status:
        raise HTTPException(
            status_code=400,
            detail="Новый статус совпадает с текущим",
        )

    old_status = tender.status
    tender.status = payload.status

    history = StatusHistory(
        tender_id=tender.id,
        old_status=old_status,
        new_status=payload.status,
        changed_by=payload.changed_by,
        reason=payload.reason,
    )
    db.add(history)
    db.commit()
    db.refresh(tender)

    publish_status_change(
        tender_id=tender.id,
        old_status=old_status.value if old_status else None,
        new_status=payload.status.value,
        changed_by=payload.changed_by,
        reason=payload.reason,
    )

    return _to_tender_response(tender)


@router.get("/{tender_id}/history", response_model=list[StatusHistoryResponse])
def get_tender_history(tender_id: int, db: Session = Depends(get_db)):
    tender = db.get(Tender, tender_id)
    if tender is None:
        raise HTTPException(status_code=404, detail="Тендер не найден")

    history = (
        db.query(StatusHistory)
        .filter(StatusHistory.tender_id == tender_id)
        .order_by(StatusHistory.changed_at.asc())
        .all()
    )
    return [_to_history_response(record) for record in history]
