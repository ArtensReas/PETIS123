from __future__ import annotations

from app.domain.statuses import AnimalStatus


ALLOWED_TRANSITIONS: dict[AnimalStatus, set[AnimalStatus]] = {
    AnimalStatus.CAPTURED: {
        AnimalStatus.IN_TEMP_HOLD,
        AnimalStatus.UNDER_EXAM,
        AnimalStatus.TRANSFERRED,
        AnimalStatus.DECEASED,
    },
    AnimalStatus.IN_TEMP_HOLD: {
        AnimalStatus.UNDER_EXAM,
        AnimalStatus.TRANSFERRED,
        AnimalStatus.DECEASED,
    },
    AnimalStatus.UNDER_EXAM: {
        AnimalStatus.AGGRESSIVE_CONFIRMED,
        AnimalStatus.IN_SHELTER,
        AnimalStatus.DECEASED,
    },
    AnimalStatus.AGGRESSIVE_CONFIRMED: {
        AnimalStatus.TRANSFERRED,
        AnimalStatus.DECEASED,
    },
    AnimalStatus.IN_SHELTER: {
        AnimalStatus.READY_FOR_ADOPTION,
        AnimalStatus.DECEASED,
    },
    AnimalStatus.READY_FOR_ADOPTION: {
        AnimalStatus.ADOPTED,
        AnimalStatus.DECEASED,
    },
    AnimalStatus.ADOPTED: {
        AnimalStatus.RETURNED,
    },
    AnimalStatus.RETURNED: {
        AnimalStatus.IN_SHELTER,
    },
}


class StatusTransitionError(ValueError):
    pass


class AnimalStatusMachine:
    @staticmethod
    def validate(current: AnimalStatus, new: AnimalStatus) -> None:
        allowed = ALLOWED_TRANSITIONS.get(current, set())
        if new not in allowed:
            raise StatusTransitionError(f"Transition {current} -> {new} is not allowed")
