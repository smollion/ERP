from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ProductionOrderCreate(BaseModel):
    material_id: int
    bom_id: int | None = None
    planned_qty: float
    remark: str = ""


class ProductionOrderUpdate(BaseModel):
    status: str | None = None
    completed_qty: float | None = None
    remark: str | None = None


class ProductionOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_no: str
    material_id: int
    material_name: str | None = None
    bom_id: int | None
    planned_qty: float
    completed_qty: float
    status: str
    remark: str
    created_at: datetime


class RequisitionItemCreate(BaseModel):
    material_id: int
    quantity: float


class RequisitionCreate(BaseModel):
    production_order_id: int
    warehouse_id: int
    remark: str = ""
    items: list[RequisitionItemCreate]


class RequisitionItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_name: str | None = None
    quantity: float


class RequisitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_no: str
    production_order_id: int
    warehouse_id: int
    warehouse_name: str | None = None
    status: str
    remark: str
    created_at: datetime
    items: list[RequisitionItemResponse]
