from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.shipping import ShippingOrder, ShippingOrderItem
from app.schemas.shipping import (
    ShippingOrderCreate,
    ShippingOrderUpdate,
    ShippingOrderResponse,
    ShippingItemResponse,
)
from app.services.inventory_service import process_shipping

router = APIRouter()


async def _gen_sh_no(db: AsyncSession) -> str:
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count()).select_from(ShippingOrder).where(
            ShippingOrder.order_no.like(f"SH-{today}%")
        )
    )
    count = result.scalar() or 0
    return f"SH-{today}{(count + 1):04d}"


def _item_to_response(item: ShippingOrderItem) -> ShippingItemResponse:
    return ShippingItemResponse(
        id=item.id,
        material_id=item.material_id,
        material_name=item.material.name if item.material else None,
        quantity=item.quantity,
    )


def _order_to_response(order: ShippingOrder) -> ShippingOrderResponse:
    return ShippingOrderResponse(
        id=order.id,
        order_no=order.order_no,
        customer_id=order.customer_id,
        customer_name=order.customer.name if order.customer else None,
        warehouse_id=order.warehouse_id,
        warehouse_name=order.warehouse.name if order.warehouse else None,
        status=order.status,
        remark=order.remark or "",
        created_at=order.created_at,
        items=[_item_to_response(i) for i in order.items],
    )


@router.get("/orders", response_model=dict)
async def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(ShippingOrder).order_by(ShippingOrder.id.desc())
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return {"total": total, "page": page, "page_size": page_size, "items": [_order_to_response(o) for o in items]}


@router.post("/orders", response_model=ShippingOrderResponse)
async def create_order(
    data: ShippingOrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order_no = await _gen_sh_no(db)
    order = ShippingOrder(
        order_no=order_no,
        customer_id=data.customer_id,
        warehouse_id=data.warehouse_id,
        remark=data.remark or "",
    )
    db.add(order)
    await db.flush()
    for item in data.items:
        db.add(ShippingOrderItem(
            order_id=order.id,
            material_id=item.material_id,
            quantity=item.quantity,
        ))
    await db.flush()
    await db.refresh(order)
    return _order_to_response(order)


@router.get("/orders/{id}", response_model=ShippingOrderResponse)
async def get_order(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ShippingOrder).where(ShippingOrder.id == id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="发货单未找到")
    return _order_to_response(order)


@router.put("/orders/{id}", response_model=ShippingOrderResponse)
async def update_order(
    id: int,
    data: ShippingOrderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ShippingOrder).where(ShippingOrder.id == id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="发货单未找到")
    if data.status is not None:
        order.status = data.status
    if data.remark is not None:
        order.remark = data.remark
    await db.flush()
    await db.refresh(order)
    return _order_to_response(order)


@router.post("/orders/{id}/confirm", response_model=ShippingOrderResponse)
async def confirm_order(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ShippingOrder).where(ShippingOrder.id == id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="发货单未找到")
    await process_shipping(order, db)
    await db.refresh(order)
    return _order_to_response(order)


@router.delete("/orders/{id}")
async def delete_order(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ShippingOrder).where(ShippingOrder.id == id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="发货单未找到")
    await db.delete(order)
    await db.flush()
    return {"message": "ok"}
