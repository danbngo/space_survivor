from __future__ import annotations

import random

from .base import EncounterDefinition
from .probe import is_available as probe_available
from .probe import run as probe_run


ENCOUNTERS: list[EncounterDefinition] = [
    EncounterDefinition(
        encounter_id="probe",
        title="Probe Contact",
        requirement=probe_available,
        run=probe_run,
    ),
]


def available_encounters(state: dict) -> list[EncounterDefinition]:
    return [encounter for encounter in ENCOUNTERS if encounter.requirement(state)]


def draw_encounter(state: dict) -> EncounterDefinition | None:
    pool = available_encounters(state)
    if not pool:
        return None
    return random.choice(pool)


def run_encounter(state: dict, config) -> str:
    encounter = draw_encounter(state)
    if encounter is None:
        return "continue"
    return encounter.run(state, config)
