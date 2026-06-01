from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.purchase import PurchaseOrder, PurchaseOrderItem, StockInOrder, StockInItem
from app.schemas.purchase import (
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
    PurchaseOrderResponse,
    PurchaseOrderItemResponse,
    StockInOrderCreate,
    StockInOrderResponse,
    StockInOrderItemResponse,
)
from app.services.inventory_service import process_stock_in

router = APIRouter()


async def _gen_po_no(db: AsyncSession) -> str:
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count()).select_from(PurchaseOrder).where(
            PurchaseOrder.order_no.like(f"PO-{today}%")
        )
    )
    count = result.scalar() or 0
    return f"PO-{today}{(count + 1):04d}"


async def _gen_si_no(db: AsyncSession) -> str:
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count()).select_from(StockInOrder).where(
            StockInOrder.order_no.like(f"SI-{today}%")
        )
    )
    count = result.scalar() or 0
    return f"SI-{today}{(count + 1):04d}"


def _po_item_to_response(item: PurchaseOrderItem) -> PurchaseOrderItemResponse:
    return PurchaseOrderItemResponse(
        id=item.id,
        material_id=item.material_id,
        material_name=item.material.name if item.material else None,
        quantity=item.quantity,
        price=item.price,
        received_qty=item.received_qty,
    )


def _po_to_response(po: PurchaseOrder) -> PurchaseOrderResponse:
    return PurchaseOrderResponse(
        id=po.id,
        order_no=po.order_no,
        supplier_id=po.supplier_id,
        supplier_name=po.supplier.name if po.supplier else None,
        status=po.status,
        total_amount=po.total_amount,
        remark=po.remark or "",
        created_at=po.created_at,
        items=[_po_item_to_response(i) for i in po.items],
    )


def _si_item_to_response(item: StockInItem) -> StockInOrderItemResponse:
    return StockInOrderItemResponse(
        id=item.id,
        material_id=item.material_id,
        material_name=item.material.name if item.material else None,
        quantity=item.quantity,
    )


def _si_to_response(si: StockInOrder) -> StockInOrderResponse:
    return StockInOrderResponse(
        id=si.id,
        order_no=si.order_no,
        purchase_order_id=si.purchase_order_id,
        warehouse_id=si.warehouse_id,
        warehouse_name=si.warehouse.name if si.warehouse else None,
        status=si.status,
        remark=si.remark or "",
        created_at=si.created_at,
        items=[_si_item_to_response(i) for i in si.items],
    )


# --- Purchase Orders ---
@router.get("/orders", response_model=dict)
async def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(PurchaseOrder).order_by(PurchaseOrder.id.desc())
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return {"total": total, "page": page, "page_size": page_size, "items": [_po_to_response(po) for po in items]}


@router.post("/orders", response_model=PurchaseOrderResponse)
async def create_order(
    data: PurchaseOrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order_no = await _gen_po_no(db)
    total = sum(i.quantity * i.price for i in data.items)
    po = PurchaseOrder(
        order_no=order_no,
        supplier_id=data.supplier_id,
        total_amount=total,
        remark=data.remark or "",
    )
    db.add(po)
    await db.flush()
    for item in data.items:
        db.add(PurchaseOrderItem(
            order_id=po.id,
            material_id=item.material_id,
            quantity=item.quantity,
            price=item.price,
        ))
    await db.flush()
    await db.refresh(po)
    return _po_to_response(po)


@router.get("/orders/{id}", response_model=PurchaseOrderResponse)
async def get_order(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(PurchaseOrder).where(PurchaseOrder.id == id))
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(status_code=404, detail="采购订单未找到")
    return _po_to_response(po)


@router.put("/orders/{id}", response_model=PurchaseOrderResponse)
async def update_order(
    id: int,
    data: PurchaseOrderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(PurchaseOrder).where(PurchaseOrder.id == id))
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(status_code=404, detail="采购订单未找到")
    if data.status is not None:
        po.status = data.status
    if data.remark is not None:
        po.remark = data.remark
    await db.flush()
    await db.refresh(po)
    return _po_to_response(po)


@router.delete("/orders/{id}")
async def delete_order(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(PurchaseOrder).where(PurchaseOrder.id == id))
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(status_code=404, detail="采购订单未找到")
    await db.delete(po)
    await db.flush()
    return {"message": "ok"}


# --- Stock In ---
@router.post("/stock-in", response_model=StockInOrderResponse)
async def create_stock_in(
    data: StockInOrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order_no = await _gen_si_no(db)
    si = StockInOrder(
        order_no=order_no,
        purchase_order_id=data.purchase_order_id,
        warehouse_id=data.warehouse_id,
        remark=data.remark or "",
    )
    db.add(si)
    await db.flush()
    for item in data.items:
        db.add(StockInItem(
            order_id=si.id,
            material_id=item.material_id,
            quantity=item.quantity,
        ))
    await db.flush()
    await db.refresh(si)
    return _si_to_response(si)


@router.get("/stock-in", response_model=dict)
async def list_stock_in(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(StockInOrder).order_by(StockInOrder.id.desc())
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return {"total": total, "page": page, "page_size": page_size, "items": [_si_to_response(si) for si in items]}


@router.get("/stock-in/{id}", response_model=StockInOrderResponse)
async def get_stock_in(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(StockInOrder).where(StockInOrder.id == id))
    si = result.scalar_one_or_none()
    if not si:
        raise HTTPException(status_code=404, detail="入库单未找到")
    return _si_to_response(si)


@router.post("/stock-in/{id}/confirm", response_model=StockInOrderResponse)
async def confirm_stock_in(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(StockInOrder).where(StockInOrder.id == id))
    si = result.scalar_one_or_none()
    if not si:
        raise HTTPException(status_code=404, detail="入库单未找到")
    await process_stock_in(si, db)
    await db.refresh(si)
    return _si_to_response(si)
