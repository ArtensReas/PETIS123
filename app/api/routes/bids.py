from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.routes.utils import Page
from app.db.session import get_session
from app.models.bid import Bid
from app.models.animal import Animal
from app.schemas.bid import BidCreate, BidRead

router = APIRouter()


def _to_bid_read(bid: Bid) -> BidRead:
    data = BidRead.model_validate(bid)
    data.animal_ids = [a.id for a in (getattr(bid, "animals", []) or [])]
    return data



@router.get("/", response_model=Page[BidRead])
async def list_bids(
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    limit = min(max(limit, 1), 200)

    stmt = select(Bid).options(selectinload(Bid.animals)).order_by(Bid.id.desc()).limit(limit).offset(offset)
    items = (await session.execute(stmt)).scalars().all()

    total = await session.scalar(select(func.count()).select_from(Bid))
    return Page(items=[_to_bid_read(i) for i in items], limit=limit, offset=offset, total=int(total or 0))


@router.post("/", response_model=BidRead, status_code=201)
async def create_bid(payload: BidCreate, session: AsyncSession = Depends(get_session)):
    exists = await session.scalar(select(Bid).where(Bid.number == payload.number))
    if exists:
        raise HTTPException(status_code=409, detail="bid number already exists")

    data = payload.model_dump()
    animal_ids = data.pop('animal_ids', [])
    obj = Bid(**data)
    session.add(obj)

    if animal_ids:
        animals = (await session.execute(select(Animal).where(Animal.id.in_(animal_ids)))).scalars().all()
        if len(animals) != len(set(animal_ids)):
            raise HTTPException(status_code=400, detail='Some animal_ids do not exist')
        obj.animals = animals

    await session.commit()
    await session.refresh(obj)
    return _to_bid_read(obj)
@router.get("/{bid_id}", response_model=BidRead)
async def get_bid(bid_id: int, session: AsyncSession = Depends(get_session)):
    obj = (await session.execute(select(Bid).options(selectinload(Bid.animals)).where(Bid.id == bid_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="bid not found")
    return _to_bid_read(obj)