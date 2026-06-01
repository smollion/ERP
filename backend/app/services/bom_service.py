"""BOM service for expanding BOMs into material lists."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.bom import BomHeader, BomDetail


async def expand_bom(bom_id: int, quantity: float, db: AsyncSession) -> list[dict]:
    """Expand a BOM by quantity, returning flat list of {material_id, quantity}."""
    result = await db.execute(
        select(BomDetail).where(BomDetail.header_id == bom_id)
    )
    details = result.scalars().all()
    return [
        {"material_id": d.material_id, "quantity": d.quantity * quantity}
        for d in details
    ]


async def get_active_bom_for_material(material_id: int, db: AsyncSession) -> BomHeader | None:
    """Get the active BOM for a given finished-good material."""
    result = await db.execute(
        select(BomHeader).where(
            BomHeader.material_id == material_id,
            BomHeader.status == "active",
        ).order_by(BomHeader.id.desc()).limit(1)
    )
    return result.scalar_one_or_none()
