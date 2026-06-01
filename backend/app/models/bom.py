from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class BomHeader(Base):
    """BOM 表头"""
    __tablename__ = "bom_headers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    material_id: Mapped[int] = mapped_column(Integer, ForeignKey("materials.id"), nullable=False)
    version: Mapped[str] = mapped_column(String(20), default="1.0")
    status: Mapped[str] = mapped_column(String(20), default="active")  # active / inactive
    remark: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    material = relationship("Material", foreign_keys=[material_id], lazy="joined")
    details = relationship("BomDetail", back_populates="header", cascade="all, delete-orphan", lazy="joined")


class BomDetail(Base):
    """BOM 明细"""
    __tablename__ = "bom_details"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    header_id: Mapped[int] = mapped_column(Integer, ForeignKey("bom_headers.id"), nullable=False)
    material_id: Mapped[int] = mapped_column(Integer, ForeignKey("materials.id"), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    remark: Mapped[str] = mapped_column(Text, default="")

    header = relationship("BomHeader", back_populates="details")
    material = relationship("Material", foreign_keys=[material_id], lazy="joined")
