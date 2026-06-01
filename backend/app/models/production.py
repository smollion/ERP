from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ProductionOrder(Base):
    """生产工单"""
    __tablename__ = "production_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_no: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    material_id: Mapped[int] = mapped_column(Integer, ForeignKey("materials.id"), nullable=False)
    bom_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("bom_headers.id"), nullable=True)
    planned_qty: Mapped[float] = mapped_column(Float, nullable=False)
    completed_qty: Mapped[float] = mapped_column(Float, default=0)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending / in_progress / completed / cancelled
    remark: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    material = relationship("Material", foreign_keys=[material_id], lazy="joined")
    bom = relationship("BomHeader", foreign_keys=[bom_id], lazy="joined")
    requisitions = relationship("MaterialRequisition", back_populates="production_order", lazy="selectin")


class MaterialRequisition(Base):
    """领料单"""
    __tablename__ = "material_requisitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_no: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    production_order_id: Mapped[int] = mapped_column(Integer, ForeignKey("production_orders.id"), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(Integer, ForeignKey("warehouses.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft")  # draft / confirmed
    remark: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    production_order = relationship("ProductionOrder", back_populates="requisitions")
    warehouse = relationship("Warehouse", foreign_keys=[warehouse_id], lazy="joined")
    items = relationship("MaterialRequisitionItem", back_populates="requisition", cascade="all, delete-orphan", lazy="joined")


class MaterialRequisitionItem(Base):
    """领料单明细"""
    __tablename__ = "material_requisition_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    requisition_id: Mapped[int] = mapped_column(Integer, ForeignKey("material_requisitions.id"), nullable=False)
    material_id: Mapped[int] = mapped_column(Integer, ForeignKey("materials.id"), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    remark: Mapped[str] = mapped_column(Text, default="")

    requisition = relationship("MaterialRequisition", back_populates="items")
    material = relationship("Material", foreign_keys=[material_id], lazy="joined")
