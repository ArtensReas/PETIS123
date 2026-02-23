from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.routes.utils import Page
from app.db.session import get_session
from app.models.animal import Animal
from app.models.animal_special_mark import AnimalSpecialMark
from app.schemas.animal import AnimalCreate, AnimalRead
from app.services.animal_domain_service import AnimalDomainService

router = APIRouter()


def _to_animal_read(animal: Animal) -> AnimalRead:
    data = AnimalRead.model_validate(animal)
    data.special_marks = [m.mark for m in (getattr(animal, "special_marks_items", []) or [])]
    return data


@router.get("/", response_model=Page[AnimalRead])
async def list_animals(
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    limit = min(max(limit, 1), 200)

    stmt = (
        select(Animal)
        .options(selectinload(Animal.special_marks_items))
        .order_by(Animal.id.desc())
        .limit(limit)
        .offset(offset)
    )
    items = (await session.execute(stmt)).scalars().all()
    total = await session.scalar(select(func.count()).select_from(Animal))
    return Page(
        items=[_to_animal_read(i) for i in items],
        limit=limit,
        offset=offset,
        total=int(total or 0),
    )


@router.post("/", response_model=AnimalRead, status_code=201)
async def create_animal(payload: AnimalCreate, session: AsyncSession = Depends(get_session)):
    exists = await session.scalar(select(Animal).where(Animal.ident_number == payload.ident_number))
    if exists:
        raise HTTPException(status_code=409, detail="ident_number already exists")

    data = payload.model_dump()
    marks = data.pop("special_marks", [])
    obj = Animal(**data)
    session.add(obj)

    for m in marks:
        session.add(AnimalSpecialMark(animal=obj, mark=m))

    await session.commit()
    await session.refresh(obj)
    # reload marks for response (selectinload works on query; relationship is already present after commit)
    return _to_animal_read(obj)


@router.get("/{animal_id}", response_model=AnimalRead)
async def get_animal(animal_id: int, session: AsyncSession = Depends(get_session)):
    obj = (
        await session.execute(
            select(Animal)
            .options(selectinload(Animal.special_marks_items))
            .where(Animal.id == animal_id)
        )
    ).scalar_one_or_none()

    if not obj:
        raise HTTPException(status_code=404, detail="animal not found")
    return _to_animal_read(obj)


# ------------------------------
# Domain actions (status changes)
# ------------------------------

@router.post("/{animal_id}/actions/start-vet-exam", response_model=AnimalRead)
async def start_vet_exam(animal_id: int, session: AsyncSession = Depends(get_session)):
    animal = await AnimalDomainService.start_vet_exam(session, animal_id)
    return _to_animal_read(animal)


@router.post("/{animal_id}/actions/confirm-aggressive", response_model=AnimalRead)
async def confirm_aggressive(animal_id: int, session: AsyncSession = Depends(get_session)):
    animal = await AnimalDomainService.confirm_aggressive(session, animal_id)
    return _to_animal_read(animal)


@router.post("/{animal_id}/actions/move-to-shelter", response_model=AnimalRead)
async def move_to_shelter(animal_id: int, session: AsyncSession = Depends(get_session)):
    animal = await AnimalDomainService.move_to_shelter(session, animal_id)
    return _to_animal_read(animal)


@router.post("/{animal_id}/actions/ready-for-adoption", response_model=AnimalRead)
async def ready_for_adoption(animal_id: int, session: AsyncSession = Depends(get_session)):
    animal = await AnimalDomainService.mark_ready_for_adoption(session, animal_id)
    return _to_animal_read(animal)


@router.post("/{animal_id}/actions/adopt", response_model=AnimalRead)
async def adopt(animal_id: int, session: AsyncSession = Depends(get_session)):
    animal = await AnimalDomainService.adopt(session, animal_id)
    return _to_animal_read(animal)


@router.post("/{animal_id}/actions/transfer", response_model=AnimalRead)
async def transfer(animal_id: int, session: AsyncSession = Depends(get_session)):
    animal = await AnimalDomainService.transfer(session, animal_id)
    return _to_animal_read(animal)


@router.post("/{animal_id}/actions/mark-deceased", response_model=AnimalRead)
async def mark_deceased(animal_id: int, session: AsyncSession = Depends(get_session)):
    animal = await AnimalDomainService.mark_deceased(session, animal_id)
    return _to_animal_read(animal)
