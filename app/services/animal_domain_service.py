from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.animal_status_machine import AnimalStatusMachine, StatusTransitionError
from app.domain.statuses import AnimalStatus
from app.models.animal import Animal
from app.models.animal_status_history import AnimalStatusHistory


class AnimalDomainService:
    """Single entry point for animal state changes.

    Status is a consequence of domain actions (vet exam, transfer, adoption, etc.),
    not a field to be changed directly via API.
    """

    @staticmethod
    async def _get_animal(db: AsyncSession, animal_id: int) -> Animal:
        animal = await db.get(Animal, animal_id)
        if not animal:
            raise HTTPException(status_code=404, detail="Animal not found")
        return animal

    @staticmethod
    async def _apply_status(
        db: AsyncSession,
        animal: Animal,
        new_status: AnimalStatus,
        reason: str,
    ) -> None:
        current = AnimalStatus(animal.status)
        try:
            AnimalStatusMachine.validate(current, new_status)
        except StatusTransitionError as e:
            raise HTTPException(status_code=400, detail=str(e))

        db.add(
            AnimalStatusHistory(
                animal_id=animal.id,
                from_status=current,
                to_status=new_status,
                reason=reason,
            )
        )
        animal.status = new_status

    # -------------------
    # DOMAIN ACTIONS
    # -------------------

    @staticmethod
    async def start_vet_exam(db: AsyncSession, animal_id: int) -> Animal:
        animal = await AnimalDomainService._get_animal(db, animal_id)
        await AnimalDomainService._apply_status(db, animal, AnimalStatus.UNDER_EXAM, "Vet exam started")
        await db.commit()
        await db.refresh(animal)
        return animal

    @staticmethod
    async def confirm_aggressive(db: AsyncSession, animal_id: int) -> Animal:
        animal = await AnimalDomainService._get_animal(db, animal_id)
        await AnimalDomainService._apply_status(db, animal, AnimalStatus.AGGRESSIVE_CONFIRMED, "Aggression confirmed")
        await db.commit()
        await db.refresh(animal)
        return animal

    @staticmethod
    async def move_to_shelter(db: AsyncSession, animal_id: int) -> Animal:
        animal = await AnimalDomainService._get_animal(db, animal_id)
        await AnimalDomainService._apply_status(db, animal, AnimalStatus.IN_SHELTER, "Moved to shelter")
        await db.commit()
        await db.refresh(animal)
        return animal

    @staticmethod
    async def mark_ready_for_adoption(db: AsyncSession, animal_id: int) -> Animal:
        animal = await AnimalDomainService._get_animal(db, animal_id)
        await AnimalDomainService._apply_status(db, animal, AnimalStatus.READY_FOR_ADOPTION, "Ready for adoption")
        await db.commit()
        await db.refresh(animal)
        return animal

    @staticmethod
    async def adopt(db: AsyncSession, animal_id: int) -> Animal:
        animal = await AnimalDomainService._get_animal(db, animal_id)
        # additional business invariant: adoption only from READY_FOR_ADOPTION
        if AnimalStatus(animal.status) != AnimalStatus.READY_FOR_ADOPTION:
            raise HTTPException(status_code=400, detail="Animal is not ready for adoption")
        await AnimalDomainService._apply_status(db, animal, AnimalStatus.ADOPTED, "Adopted")
        await db.commit()
        await db.refresh(animal)
        return animal

    @staticmethod
    async def mark_deceased(db: AsyncSession, animal_id: int, reason: str = "Deceased") -> Animal:
        animal = await AnimalDomainService._get_animal(db, animal_id)
        await AnimalDomainService._apply_status(db, animal, AnimalStatus.DECEASED, reason)
        await db.commit()
        await db.refresh(animal)
        return animal

    @staticmethod
    async def transfer(db: AsyncSession, animal_id: int, reason: str = "Transferred") -> Animal:
        animal = await AnimalDomainService._get_animal(db, animal_id)
        await AnimalDomainService._apply_status(db, animal, AnimalStatus.TRANSFERRED, reason)
        await db.commit()
        await db.refresh(animal)
        return animal
