from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.production import ProductionOrder, MaterialRequisition, MaterialRequisitionItem
from app.schemas.production import (
    ProductionOrderCreate,
    ProductionOrderUpdate,
    ProductionOrderResponse,
    RequisitionCreate,
    RequisitionResponse,
    RequisitionItemResponse,
)
from app.services.inventory_service import process_requisition

router = APIRouter()


async def _gen_pr_no(db: AsyncSession) -> str:
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count()).select_from(ProductionOrder).where(
            ProductionOrder.order_no.like(f"PR-{today}%")
        )
    )
    count = result.scalar() or 0
    return f"PR-{today}{(count + 1):04d}"


async def _gen_mr_no(db: AsyncSession) -> str:
    today = datetime.now().strftime("%Y%m%d")
    result = await db.execute(
        select(func.count()).select_from(MaterialRequisition).where(
            MaterialRequisition.order_no.like(f"MR-{today}%")
        )
    )
    count = result.scalar() or 0
    return f"MR-{today}{(count + 1):04d}"


def _po_to_response(po: ProductionOrder) -> ProductionOrderResponse:
    return ProductionOrderResponse(
        id=po.id,
        order_no=po.order_no,
        material_id=po.material_id,
        material_name=po.material.name if po.material else None,
        bom_id=po.bom_id,
        planned_qty=po.planned_qty,
        completed_qty=po.completed_qty,
        status=po.status,
        remark=po.remark or "",
        created_at=po.created_at,
    )


def _req_item_to_response(item: MaterialRequisitionItem) -> RequisitionItemResponse:
    return RequisitionItemResponse(
        id=item.id,
        material_id=item.material_id,
        material_name=item.material.name if item.material else None,
        quantity=item.quantity,
    )


def _req_to_response(req: MaterialRequisition) -> RequisitionResponse:
    return RequisitionResponse(
        id=req.id,
        order_no=req.order_no,
        production_order_id=req.production_order_id,
        warehouse_id=req.warehouse_id,
        warehouse_name=req.warehouse.name if req.warehouse else None,
        status=req.status,
        remark=req.remark or "",
        created_at=req.created_at,
        items=[_req_item_to_response(i) for i in req.items],
    )


# --- Production Orders ---
@router.get("/orders", response_model=dict)
async def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(ProductionOrder).order_by(ProductionOrder.id.desc())
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return {"total": total, "page": page, "page_size": page_size, "items": [_po_to_response(po) for po in items]}


@router.post("/orders", response_model=ProductionOrderResponse)
async def create_order(
    data: ProductionOrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order_no = await _gen_pr_no(db)
    po = ProductionOrder(
        order_no=order_no,
        material_id=data.material_id,
        bom_id=data.bom_id,
        planned_qty=data.planned_qty,
        remark=data.remark or "",
    )
    db.add(po)
    await db.flush()
    await db.refresh(po)
    return _po_to_response(po)


@router.get("/orders/{id}", response_model=ProductionOrderResponse)
async def get_order(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ProductionOrder).where(ProductionOrder.id == id))
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(status_code=404, detail="生产工单未找到")
    return _po_to_response(po)


@router.put("/orders/{id}", response_model=ProductionOrderResponse)
async def update_order(
    id: int,
    data: ProductionOrderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ProductionOrder).where(ProductionOrder.id == id))
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(status_code=404, detail="生产工单未找到")
    if data.status is not None:
        po.status = data.status
    if data.completed_qty is not None:
        po.completed_qty = data.completed_qty
    if data.remark is not None:
        po.remark = data.remark
    await db.flush()
    await db.refresh(po)
    return _po_to_response(po)


# --- Material Requisitions ---
@router.post("/requisitions", response_model=RequisitionResponse)
async def create_requisition(
    data: RequisitionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order_no = await _gen_mr_no(db)
    req = MaterialRequisition(
        order_no=order_no,
        production_order_id=data.production_order_id,
        warehouse_id=data.warehouse_id,
        remark=data.remark or "",
    )
    db.add(req)
    await db.flush()
    for item in data.items:
        db.add(MaterialRequisitionItem(
            requisition_id=req.id,
            material_id=item.material_id,
            quantity=item.quantity,
        ))
    await db.flush()
    await db.refresh(req)
    return _req_to_response(req)


@router.get("/requisitions", response_model=dict)
async def list_requisitions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(MaterialRequisition).order_by(MaterialRequisition.id.desc())
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return {"total": total, "page": page, "page_size": page_size, "items": [_req_to_response(r) for r in items]}


@router.post("/requisitions/{id}/confirm", response_model=RequisitionResponse)
async def confirm_requisition(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(MaterialRequisition).where(MaterialRequisition.id == id))
    req = result.scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="领料单未找到")
    await process_requisition(req, db)
    await db.refresh(req)
    return _req_to_response(req)
