from datetime import datetime

from pydantic import BaseModel, ConfigDict


class InventoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_code: str | None = None
    material_name: str | None = None
    material_category: str | None = None
    warehouse_id: int
    warehouse_name: str | None = None
    quantity: float
    updated_at: datetime


class InventoryTransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_name: str | None = None
    warehouse_id: int
    warehouse_name: str | None = None
    tx_type: str
    quantity: float
    ref_order_no: str | None = None
    remark: str | None = None
    created_at: datetime
