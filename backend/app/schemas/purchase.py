from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PurchaseOrderItemCreate(BaseModel):
    material_id: int
    quantity: float
    price: float


class PurchaseOrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_name: str | None = None
    quantity: float
    price: float
    received_qty: float


class PurchaseOrderCreate(BaseModel):
    supplier_id: int
    remark: str = ""
    items: list[PurchaseOrderItemCreate]


class PurchaseOrderUpdate(BaseModel):
    status: str | None = None
    remark: str | None = None


class PurchaseOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_no: str
    supplier_id: int
    supplier_name: str | None = None
    status: str
    total_amount: float
    remark: str
    created_at: datetime
    items: list[PurchaseOrderItemResponse]


class StockInItemCreate(BaseModel):
    material_id: int
    quantity: float


class StockInOrderCreate(BaseModel):
    purchase_order_id: int | None = None
    warehouse_id: int
    remark: str = ""
    items: list[StockInItemCreate]


class StockInOrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_name: str | None = None
    quantity: float


class StockInOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_no: str
    purchase_order_id: int | None
    warehouse_id: int
    warehouse_name: str | None = None
    status: str
    remark: str
    created_at: datetime
    items: list[StockInOrderItemResponse]
