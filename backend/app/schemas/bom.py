from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BomDetailCreate(BaseModel):
    material_id: int
    quantity: float
    remark: str = ""


class BomDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_name: str | None = None
    quantity: float
    remark: str


class BomHeaderCreate(BaseModel):
    material_id: int
    version: str
    remark: str = ""
    details: list[BomDetailCreate]


class BomHeaderUpdate(BaseModel):
    version: str | None = None
    status: str | None = None
    remark: str | None = None
    details: list[BomDetailCreate] | None = None


class BomHeaderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    material_name: str | None = None
    version: str
    status: str
    remark: str
    created_at: datetime
    details: list[BomDetailResponse]
