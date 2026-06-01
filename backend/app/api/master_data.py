import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.master_data import Material, Supplier, Customer, Warehouse
from app.schemas.master_data import (
    MaterialCreate, MaterialUpdate, MaterialResponse,
    SupplierCreate, SupplierUpdate, SupplierResponse,
    CustomerCreate, CustomerUpdate, CustomerResponse,
    WarehouseCreate, WarehouseUpdate, WarehouseResponse,
)

router = APIRouter()


def _paginate(items: list, total: int, page: int, page_size: int) -> dict:
    return {"total": total, "page": page, "page_size": page_size, "items": items}


async def _generate_code(db: AsyncSession, model, prefix: str) -> str:
    result = await db.execute(
        select(func.max(model.id))
    )
    max_id = result.scalar() or 0
    return f"{prefix}{max_id + 1:06d}"


def _make_csv_response(headers: list[str], rows: list[list], filename: str) -> StreamingResponse:
    buf = io.StringIO()
    buf.write("\ufeff")
    writer = csv.writer(buf)
    writer.writerow(headers)
    writer.writerows(rows)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue().encode("utf-8")]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _parse_csv_upload(content: bytes, expected_headers: list[str]) -> list[dict]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="CSV 文件为空或格式不正确")
    missing = set(expected_headers) - set(reader.fieldnames)
    if missing:
        raise HTTPException(status_code=400, detail=f"CSV 缺少必要列: {', '.join(missing)}")
    return list(reader)


# ===================== Materials =====================

MATERIAL_CSV_HEADERS = ["名称", "规格", "单位", "类型(raw_material/finished_good)", "安全库存", "备注"]
MATERIAL_IMPORT_KEYS = ["名称", "规格", "单位", "类型(raw_material/finished_good)", "安全库存", "备注"]


@router.get("/materials", response_model=dict)
async def list_materials(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(""),
    category: str = Query(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(Material)
    if keyword:
        q = q.where(or_(Material.code.ilike(f"%{keyword}%"), Material.name.ilike(f"%{keyword}%")))
    if category:
        q = q.where(Material.category == category)
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return _paginate([MaterialResponse.model_validate(m) for m in items], total, page, page_size)


@router.post("/materials", response_model=MaterialResponse)
async def create_material(
    data: MaterialCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    code = await _generate_code(db, Material, "MAT")
    m = Material(code=code, **data.model_dump())
    db.add(m)
    await db.flush()
    m.code = f"MAT{m.id:06d}"
    await db.flush()
    await db.refresh(m)
    return MaterialResponse.model_validate(m)


@router.get("/materials/template")
async def material_template(current_user: User = Depends(get_current_user)):
    return _make_csv_response(
        MATERIAL_CSV_HEADERS,
        [["示例物料", "100x50mm", "个", "raw_material", "10", ""]],
        "materials_template.csv",
    )


@router.get("/materials/export")
async def export_materials(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Material).order_by(Material.id))
    items = result.scalars().all()
    rows = [[m.code, m.name, m.spec, m.unit,
             "原材料" if m.category == "raw_material" else "成品",
             m.min_stock, m.remark] for m in items]
    return _make_csv_response(
        ["编码", "名称", "规格", "单位", "类型", "安全库存", "备注"],
        rows, "materials_export.csv",
    )


@router.post("/materials/import")
async def import_materials(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    rows = _parse_csv_upload(content, ["名称", "类型(raw_material/finished_good)"])
    success, errors = 0, []
    for i, row in enumerate(rows, start=2):
        name = row.get("名称", "").strip()
        category = row.get("类型(raw_material/finished_good)", "").strip()
        if not name:
            errors.append(f"第{i}行: 名称不能为空")
            continue
        if category not in ("raw_material", "finished_good"):
            errors.append(f"第{i}行: 类型必须是 raw_material 或 finished_good")
            continue
        code = await _generate_code(db, Material, "MAT")
        m = Material(
            code=code,
            name=name,
            spec=row.get("规格", "").strip(),
            unit=row.get("单位", "").strip() or "个",
            category=category,
            min_stock=float(row.get("安全库存", 0) or 0),
            remark=row.get("备注", "").strip(),
        )
        db.add(m)
        await db.flush()
        m.code = f"MAT{m.id:06d}"
        success += 1
    return {"success": success, "errors": errors}


@router.get("/materials/{id}", response_model=MaterialResponse)
async def get_material(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    m = await db.get(Material, id)
    if not m:
        raise HTTPException(status_code=404, detail="物料未找到")
    return MaterialResponse.model_validate(m)


@router.put("/materials/{id}", response_model=MaterialResponse)
async def update_material(id: int, data: MaterialUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    m = await db.get(Material, id)
    if not m:
        raise HTTPException(status_code=404, detail="物料未找到")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(m, k, v)
    await db.flush()
    await db.refresh(m)
    return MaterialResponse.model_validate(m)


@router.delete("/materials/{id}")
async def delete_material(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    m = await db.get(Material, id)
    if not m:
        raise HTTPException(status_code=404, detail="物料未找到")
    await db.delete(m)
    await db.flush()
    return {"message": "ok"}


# ===================== Suppliers =====================

SUPPLIER_CSV_HEADERS = ["名称", "联系人", "电话", "地址", "备注"]


@router.get("/suppliers", response_model=dict)
async def list_suppliers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(Supplier)
    if keyword:
        q = q.where(or_(Supplier.code.ilike(f"%{keyword}%"), Supplier.name.ilike(f"%{keyword}%")))
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return _paginate([SupplierResponse.model_validate(s) for s in items], total, page, page_size)


@router.post("/suppliers", response_model=SupplierResponse)
async def create_supplier(data: SupplierCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    code = await _generate_code(db, Supplier, "SUP")
    s = Supplier(code=code, **data.model_dump())
    db.add(s)
    await db.flush()
    s.code = f"SUP{s.id:06d}"
    await db.flush()
    await db.refresh(s)
    return SupplierResponse.model_validate(s)


@router.get("/suppliers/template")
async def supplier_template(current_user: User = Depends(get_current_user)):
    return _make_csv_response(
        SUPPLIER_CSV_HEADERS,
        [["示例供应商", "张三", "13800000000", "上海市浦东新区", ""]],
        "suppliers_template.csv",
    )


@router.get("/suppliers/export")
async def export_suppliers(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Supplier).order_by(Supplier.id))
    items = result.scalars().all()
    rows = [[s.code, s.name, s.contact, s.phone, s.address, s.remark] for s in items]
    return _make_csv_response(["编码", "名称", "联系人", "电话", "地址", "备注"], rows, "suppliers_export.csv")


@router.post("/suppliers/import")
async def import_suppliers(file: UploadFile = File(...), db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    content = await file.read()
    rows = _parse_csv_upload(content, ["名称"])
    success, errors = 0, []
    for i, row in enumerate(rows, start=2):
        name = row.get("名称", "").strip()
        if not name:
            errors.append(f"第{i}行: 名称不能为空")
            continue
        code = await _generate_code(db, Supplier, "SUP")
        s = Supplier(
            code=code, name=name,
            contact=row.get("联系人", "").strip(),
            phone=row.get("电话", "").strip(),
            address=row.get("地址", "").strip(),
            remark=row.get("备注", "").strip(),
        )
        db.add(s)
        await db.flush()
        s.code = f"SUP{s.id:06d}"
        success += 1
    return {"success": success, "errors": errors}


@router.get("/suppliers/{id}", response_model=SupplierResponse)
async def get_supplier(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    s = await db.get(Supplier, id)
    if not s:
        raise HTTPException(status_code=404, detail="供应商未找到")
    return SupplierResponse.model_validate(s)


@router.put("/suppliers/{id}", response_model=SupplierResponse)
async def update_supplier(id: int, data: SupplierUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    s = await db.get(Supplier, id)
    if not s:
        raise HTTPException(status_code=404, detail="供应商未找到")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    await db.flush()
    await db.refresh(s)
    return SupplierResponse.model_validate(s)


@router.delete("/suppliers/{id}")
async def delete_supplier(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    s = await db.get(Supplier, id)
    if not s:
        raise HTTPException(status_code=404, detail="供应商未找到")
    await db.delete(s)
    await db.flush()
    return {"message": "ok"}


# ===================== Customers =====================

CUSTOMER_CSV_HEADERS = ["名称", "联系人", "电话", "地址", "备注"]


@router.get("/customers", response_model=dict)
async def list_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(Customer)
    if keyword:
        q = q.where(or_(Customer.code.ilike(f"%{keyword}%"), Customer.name.ilike(f"%{keyword}%")))
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return _paginate([CustomerResponse.model_validate(c) for c in items], total, page, page_size)


@router.post("/customers", response_model=CustomerResponse)
async def create_customer(data: CustomerCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    code = await _generate_code(db, Customer, "CUS")
    c = Customer(code=code, **data.model_dump())
    db.add(c)
    await db.flush()
    c.code = f"CUS{c.id:06d}"
    await db.flush()
    await db.refresh(c)
    return CustomerResponse.model_validate(c)


@router.get("/customers/template")
async def customer_template(current_user: User = Depends(get_current_user)):
    return _make_csv_response(
        CUSTOMER_CSV_HEADERS,
        [["示例客户", "李四", "13900000000", "北京市朝阳区", ""]],
        "customers_template.csv",
    )


@router.get("/customers/export")
async def export_customers(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Customer).order_by(Customer.id))
    items = result.scalars().all()
    rows = [[c.code, c.name, c.contact, c.phone, c.address, c.remark] for c in items]
    return _make_csv_response(["编码", "名称", "联系人", "电话", "地址", "备注"], rows, "customers_export.csv")


@router.post("/customers/import")
async def import_customers(file: UploadFile = File(...), db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    content = await file.read()
    rows = _parse_csv_upload(content, ["名称"])
    success, errors = 0, []
    for i, row in enumerate(rows, start=2):
        name = row.get("名称", "").strip()
        if not name:
            errors.append(f"第{i}行: 名称不能为空")
            continue
        code = await _generate_code(db, Customer, "CUS")
        c = Customer(
            code=code, name=name,
            contact=row.get("联系人", "").strip(),
            phone=row.get("电话", "").strip(),
            address=row.get("地址", "").strip(),
            remark=row.get("备注", "").strip(),
        )
        db.add(c)
        await db.flush()
        c.code = f"CUS{c.id:06d}"
        success += 1
    return {"success": success, "errors": errors}


@router.get("/customers/{id}", response_model=CustomerResponse)
async def get_customer(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    c = await db.get(Customer, id)
    if not c:
        raise HTTPException(status_code=404, detail="客户未找到")
    return CustomerResponse.model_validate(c)


@router.put("/customers/{id}", response_model=CustomerResponse)
async def update_customer(id: int, data: CustomerUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    c = await db.get(Customer, id)
    if not c:
        raise HTTPException(status_code=404, detail="客户未找到")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(c, k, v)
    await db.flush()
    await db.refresh(c)
    return CustomerResponse.model_validate(c)


@router.delete("/customers/{id}")
async def delete_customer(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    c = await db.get(Customer, id)
    if not c:
        raise HTTPException(status_code=404, detail="客户未找到")
    await db.delete(c)
    await db.flush()
    return {"message": "ok"}


# ===================== Warehouses =====================

WAREHOUSE_CSV_HEADERS = ["名称", "位置", "备注"]


@router.get("/warehouses", response_model=dict)
async def list_warehouses(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(Warehouse)
    if keyword:
        q = q.where(or_(Warehouse.code.ilike(f"%{keyword}%"), Warehouse.name.ilike(f"%{keyword}%")))
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return _paginate([WarehouseResponse.model_validate(w) for w in items], total, page, page_size)


@router.post("/warehouses", response_model=WarehouseResponse)
async def create_warehouse(data: WarehouseCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    code = await _generate_code(db, Warehouse, "WH")
    w = Warehouse(code=code, **data.model_dump())
    db.add(w)
    await db.flush()
    w.code = f"WH{w.id:06d}"
    await db.flush()
    await db.refresh(w)
    return WarehouseResponse.model_validate(w)


@router.get("/warehouses/template")
async def warehouse_template(current_user: User = Depends(get_current_user)):
    return _make_csv_response(
        WAREHOUSE_CSV_HEADERS,
        [["主仓库", "A区1号楼", ""]],
        "warehouses_template.csv",
    )


@router.get("/warehouses/export")
async def export_warehouses(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Warehouse).order_by(Warehouse.id))
    items = result.scalars().all()
    rows = [[w.code, w.name, w.location, w.remark] for w in items]
    return _make_csv_response(["编码", "名称", "位置", "备注"], rows, "warehouses_export.csv")


@router.post("/warehouses/import")
async def import_warehouses(file: UploadFile = File(...), db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    content = await file.read()
    rows = _parse_csv_upload(content, ["名称"])
    success, errors = 0, []
    for i, row in enumerate(rows, start=2):
        name = row.get("名称", "").strip()
        if not name:
            errors.append(f"第{i}行: 名称不能为空")
            continue
        code = await _generate_code(db, Warehouse, "WH")
        w = Warehouse(
            code=code, name=name,
            location=row.get("位置", "").strip(),
            remark=row.get("备注", "").strip(),
        )
        db.add(w)
        await db.flush()
        w.code = f"WH{w.id:06d}"
        success += 1
    return {"success": success, "errors": errors}


@router.get("/warehouses/{id}", response_model=WarehouseResponse)
async def get_warehouse(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    w = await db.get(Warehouse, id)
    if not w:
        raise HTTPException(status_code=404, detail="仓库未找到")
    return WarehouseResponse.model_validate(w)


@router.put("/warehouses/{id}", response_model=WarehouseResponse)
async def update_warehouse(id: int, data: WarehouseUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    w = await db.get(Warehouse, id)
    if not w:
        raise HTTPException(status_code=404, detail="仓库未找到")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(w, k, v)
    await db.flush()
    await db.refresh(w)
    return WarehouseResponse.model_validate(w)


@router.delete("/warehouses/{id}")
async def delete_warehouse(id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    w = await db.get(Warehouse, id)
    if not w:
        raise HTTPException(status_code=404, detail="仓库未找到")
    await db.delete(w)
    await db.flush()
    return {"message": "ok"}
