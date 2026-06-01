"""Inventory service for stock-in, requisition, and shipping operations."""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory import Inventory, InventoryTransaction
from app.models.master_data import Material
from app.models.purchase import StockInOrder, StockInItem
from app.models.production import MaterialRequisition, MaterialRequisitionItem
from app.models.shipping import ShippingOrder, ShippingOrderItem


async def process_stock_in(order: StockInOrder, db: AsyncSession) -> None:
    """Confirm stock-in: add inventory and create transactions."""
    if order.status == "confirmed":
        return
    for item in order.items:
        result = await db.execute(
            select(Inventory).where(
                Inventory.material_id == item.material_id,
                Inventory.warehouse_id == order.warehouse_id,
            )
        )
        inv = result.scalar_one_or_none()
        if inv:
            inv.quantity += item.quantity
        else:
            inv = Inventory(
                material_id=item.material_id,
                warehouse_id=order.warehouse_id,
                quantity=item.quantity,
            )
            db.add(inv)
        tx = InventoryTransaction(
            material_id=item.material_id,
            warehouse_id=order.warehouse_id,
            tx_type="stock_in",
            quantity=item.quantity,
            ref_order_no=order.order_no,
        )
        db.add(tx)
    order.status = "confirmed"
    await db.flush()


async def process_requisition(requisition: MaterialRequisition, db: AsyncSession) -> None:
    """Confirm requisition: reduce inventory and create transactions."""
    if requisition.status == "confirmed":
        return
    for item in requisition.items:
        result = await db.execute(
            select(Inventory).where(
                Inventory.material_id == item.material_id,
                Inventory.warehouse_id == requisition.warehouse_id,
            )
        )
        inv = result.scalar_one_or_none()
        if not inv or inv.quantity < item.quantity:
            mat = await db.get(Material, item.material_id)
            name = mat.name if mat else str(item.material_id)
            raise HTTPException(
                status_code=400,
                detail=f"物料 {name} 库存不足",
            )
        inv.quantity -= item.quantity
        tx = InventoryTransaction(
            material_id=item.material_id,
            warehouse_id=requisition.warehouse_id,
            tx_type="requisition",
            quantity=-item.quantity,
            ref_order_no=requisition.order_no,
        )
        db.add(tx)
    requisition.status = "confirmed"
    await db.flush()


async def process_shipping(order: ShippingOrder, db: AsyncSession) -> None:
    """Confirm shipping: reduce inventory and create transactions."""
    if order.status == "confirmed":
        return
    for item in order.items:
        result = await db.execute(
            select(Inventory).where(
                Inventory.material_id == item.material_id,
                Inventory.warehouse_id == order.warehouse_id,
            )
        )
        inv = result.scalar_one_or_none()
        if not inv or inv.quantity < item.quantity:
            mat = await db.get(Material, item.material_id)
            name = mat.name if mat else str(item.material_id)
            raise HTTPException(
                status_code=400,
                detail=f"物料 {name} 库存不足",
            )
        inv.quantity -= item.quantity
        tx = InventoryTransaction(
            material_id=item.material_id,
            warehouse_id=order.warehouse_id,
            tx_type="shipping",
            quantity=-item.quantity,
            ref_order_no=order.order_no,
        )
        db.add(tx)
    order.status = "confirmed"
    await db.flush()
