from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


RequirementFn = Callable[[dict], bool]
RunnerFn = Callable[[dict, object], str]


@dataclass(frozen=True, slots=True)
class EncounterDefinition:
    encounter_id: str
    title: str
    requirement: RequirementFn
    run: RunnerFn
