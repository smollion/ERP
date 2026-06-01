from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.inventory import Inventory, InventoryTransaction
from app.models.master_data import Material, Warehouse
from app.schemas.inventory import InventoryResponse, InventoryTransactionResponse

router = APIRouter()


def _inv_to_response(inv: Inventory) -> dict:
    return InventoryResponse(
        id=inv.id,
        material_id=inv.material_id,
        material_code=inv.material.code if inv.material else None,
        material_name=inv.material.name if inv.material else None,
        material_category=inv.material.category if inv.material else None,
        warehouse_id=inv.warehouse_id,
        warehouse_name=inv.warehouse.name if inv.warehouse else None,
        quantity=inv.quantity,
        updated_at=inv.updated_at,
    ).model_dump()


def _tx_to_response(tx: InventoryTransaction) -> dict:
    return InventoryTransactionResponse(
        id=tx.id,
        material_id=tx.material_id,
        material_name=tx.material.name if tx.material else None,
        warehouse_id=tx.warehouse_id,
        warehouse_name=tx.warehouse.name if tx.warehouse else None,
        tx_type=tx.tx_type,
        quantity=tx.quantity,
        ref_order_no=tx.ref_order_no or None,
        remark=tx.remark or None,
        created_at=tx.created_at,
    ).model_dump()


@router.get("/list", response_model=dict)
async def list_inventory(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: str = Query(""),
    keyword: str = Query(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(Inventory)
    if category or keyword:
        q = q.join(Material, Inventory.material_id == Material.id)
        conds = []
        if category:
            conds.append(Material.category == category)
        if keyword:
            conds.append(or_(Material.code.ilike(f"%{keyword}%"), Material.name.ilike(f"%{keyword}%")))
        q = q.where(and_(*conds))
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.unique().scalars().all()
    inv_items = [i for i in items if isinstance(i, Inventory)]
    if not inv_items and items:
        inv_items = items
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [_inv_to_response(inv) for inv in inv_items],
    }


@router.get("/transactions", response_model=dict)
async def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    material_id: int = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(InventoryTransaction).order_by(InventoryTransaction.id.desc())
    if material_id:
        q = q.where(InventoryTransaction.material_id == material_id)
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [_tx_to_response(tx) for tx in items],
    }


@router.get("/summary", response_model=dict)
async def get_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dashboard summary: total raw materials count, total finished goods count, low stock alerts."""
    raw_result = await db.execute(
        select(func.count())
        .select_from(Inventory)
        .join(Material, Inventory.material_id == Material.id)
        .where(Material.category == "raw_material")
        .where(Inventory.quantity > 0)
    )
    raw_count = raw_result.scalar() or 0

    fin_result = await db.execute(
        select(func.count())
        .select_from(Inventory)
        .join(Material, Inventory.material_id == Material.id)
        .where(Material.category == "finished_good")
        .where(Inventory.quantity > 0)
    )
    fin_count = fin_result.scalar() or 0

    low_stock_result = await db.execute(
        select(Inventory, Material, Warehouse)
        .join(Material, Inventory.material_id == Material.id)
        .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
        .where(Inventory.quantity <= Material.min_stock)
        .where(Material.min_stock > 0)
    )
    rows = low_stock_result.all()
    low_stock_alerts = [
        {
            "material_id": inv.material_id,
            "material_code": mat.code,
            "material_name": mat.name,
            "quantity": inv.quantity,
            "min_stock": mat.min_stock,
            "warehouse_id": inv.warehouse_id,
            "warehouse_name": wh.name if wh else "",
        }
        for inv, mat, wh in rows
    ]

    return {
        "total_raw_materials_count": raw_count,
        "total_finished_goods_count": fin_count,
        "low_stock_alerts": low_stock_alerts,
    }
