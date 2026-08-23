import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TenderStatus(str, enum.Enum):
    DRAFT = "draft"  # Черновик
    ACTIVE = "active"  # Активен
    WON = "won"  # Выигран
    LOST = "lost"  # Проигран


STATUS_LABELS = {
    TenderStatus.DRAFT: "Черновик",
    TenderStatus.ACTIVE: "Активен",
    TenderStatus.WON: "Выигран",
    TenderStatus.LOST: "Проигран",
}


class Tender(Base):
    __tablename__ = "tenders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[TenderStatus] = mapped_column(
        Enum(TenderStatus, name="tender_status"),
        default=TenderStatus.DRAFT,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    history: Mapped[list["StatusHistory"]] = relationship(
        back_populates="tender", cascade="all, delete-orphan"
    )


class StatusHistory(Base):
    __tablename__ = "status_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tender_id: Mapped[int] = mapped_column(
        ForeignKey("tenders.id", ondelete="CASCADE"), nullable=False, index=True
    )
    old_status: Mapped[TenderStatus | None] = mapped_column(
        Enum(TenderStatus, name="tender_status", create_type=False), nullable=True
    )
    new_status: Mapped[TenderStatus] = mapped_column(
        Enum(TenderStatus, name="tender_status", create_type=False), nullable=False
    )
    changed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    tender: Mapped["Tender"] = relationship(back_populates="history")
