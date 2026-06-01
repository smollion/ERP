from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ShippingItemCreate(BaseModel):
    material_id: int
    quantity: float


class ShippingOrderCreate(BaseModel):
    customer_id: int
    warehouse_id: int
    remark: str = ""
    items: list[ShippingItemCreate]


class ShippingOrderUpdate(BaseModel):
    status: str | None = None
    remark: str | None = None


class ShippingItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_name: str | None = None
    quantity: float


class ShippingOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_no: str
    customer_id: int
    customer_name: str | None = None
    warehouse_id: int
    warehouse_name: str | None = None
    status: str
    remark: str
    created_at: datetime
    items: list[ShippingItemResponse]
