from pydantic import BaseModel, ConfigDict


class MaterialCreate(BaseModel):
    name: str
    spec: str = ""
    unit: str = "个"
    category: str
    min_stock: float = 0
    remark: str = ""


class MaterialUpdate(BaseModel):
    name: str | None = None
    spec: str | None = None
    unit: str | None = None
    category: str | None = None
    min_stock: float | None = None
    remark: str | None = None


class MaterialResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    spec: str
    unit: str
    category: str
    min_stock: float
    remark: str


class SupplierCreate(BaseModel):
    name: str
    contact: str = ""
    phone: str = ""
    address: str = ""
    remark: str = ""


class SupplierUpdate(BaseModel):
    name: str | None = None
    contact: str | None = None
    phone: str | None = None
    address: str | None = None
    remark: str | None = None


class SupplierResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    contact: str
    phone: str
    address: str
    remark: str


class CustomerCreate(BaseModel):
    name: str
    contact: str = ""
    phone: str = ""
    address: str = ""
    remark: str = ""


class CustomerUpdate(BaseModel):
    name: str | None = None
    contact: str | None = None
    phone: str | None = None
    address: str | None = None
    remark: str | None = None


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    contact: str
    phone: str
    address: str
    remark: str


class WarehouseCreate(BaseModel):
    name: str
    location: str = ""
    remark: str = ""


class WarehouseUpdate(BaseModel):
    name: str | None = None
    location: str | None = None
    remark: str | None = None


class WarehouseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    location: str
    remark: str
