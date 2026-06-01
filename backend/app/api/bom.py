from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.bom import BomHeader, BomDetail
from app.models.master_data import Material
from app.schemas.bom import BomHeaderCreate, BomHeaderUpdate, BomHeaderResponse, BomDetailCreate, BomDetailResponse

router = APIRouter()


def _bom_detail_to_response(d: BomDetail) -> BomDetailResponse:
    return BomDetailResponse(
        id=d.id,
        material_id=d.material_id,
        material_name=d.material.name if d.material else None,
        quantity=d.quantity,
        remark=d.remark or "",
    )


def _bom_header_to_response(h: BomHeader) -> BomHeaderResponse:
    return BomHeaderResponse(
        id=h.id,
        material_id=h.material_id,
        material_name=h.material.name if h.material else None,
        version=h.version,
        status=h.status,
        remark=h.remark or "",
        created_at=h.created_at,
        details=[_bom_detail_to_response(d) for d in h.details],
    )


@router.get("", response_model=dict)
async def list_bom(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(BomHeader).order_by(BomHeader.id.desc())
    count_result = await db.execute(select(func.count()).select_from(q.subquery()))
    total = count_result.scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = result.scalars().all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [_bom_header_to_response(h) for h in items],
    }


@router.post("", response_model=BomHeaderResponse)
async def create_bom(
    data: BomHeaderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    header = BomHeader(
        material_id=data.material_id,
        version=data.version or "1.0",
        remark=data.remark or "",
    )
    db.add(header)
    await db.flush()
    for d in data.details:
        detail = BomDetail(
            header_id=header.id,
            material_id=d.material_id,
            quantity=d.quantity,
            remark=d.remark or "",
        )
        db.add(detail)
    await db.flush()
    await db.refresh(header)
    return _bom_header_to_response(header)


@router.get("/{id}", response_model=BomHeaderResponse)
async def get_bom(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(BomHeader).where(BomHeader.id == id))
    h = result.scalar_one_or_none()
    if not h:
        raise HTTPException(status_code=404, detail="BOM未找到")
    return _bom_header_to_response(h)


@router.put("/{id}", response_model=BomHeaderResponse)
async def update_bom(
    id: int,
    data: BomHeaderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(BomHeader).where(BomHeader.id == id))
    h = result.scalar_one_or_none()
    if not h:
        raise HTTPException(status_code=404, detail="BOM未找到")
    if data.version is not None:
        h.version = data.version
    if data.status is not None:
        h.status = data.status
    if data.remark is not None:
        h.remark = data.remark
    if data.details is not None:
        for d in list(h.details):
            await db.delete(d)
        await db.flush()
        for d in data.details:
            detail = BomDetail(
                header_id=h.id,
                material_id=d.material_id,
                quantity=d.quantity,
                remark=d.remark or "",
            )
            db.add(detail)
    await db.flush()
    await db.refresh(h)
    return _bom_header_to_response(h)


@router.delete("/{id}")
async def delete_bom(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(BomHeader).where(BomHeader.id == id))
    h = result.scalar_one_or_none()
    if not h:
        raise HTTPException(status_code=404, detail="BOM未找到")
    await db.delete(h)
    await db.flush()
    return {"message": "ok"}
