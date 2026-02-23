from __future__ import annotations

import random

from ..gameplay.progression import can_add_cargo, reveal_stat
from ..ui import display_longform_text, display_text, prompt_choice, render_menu


def is_available(state: dict) -> bool:
    return "starter_signal" not in state.get("encounters_seen", [])


def run(state: dict, config) -> None:
    display_longform_text(
        [
            "A weak distress ping leaks through static. The signal keeps repeating the same coordinate cluster.",
            "You could burn fuel to investigate or conserve what little you have. Your ship creaks as if making the decision for you.",
        ],
        config,
        title="Distress Signal",
    )

    options = [
        "Investigate the signal",
        "Ignore it and keep drifting",
    ]
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]

    reveal_stat(state, "credits")
    reveal_stat(state, "fuel")
    reveal_stat(state, "ore")
    reveal_stat(state, "scrap")
    reveal_stat(state, "cargo_capacity")

    if selected == "Investigate the signal":
        salvage = random.randint(1, 2)
        state["fuel"] = max(0, int(state.get("fuel", 0)) - 1)
        if can_add_cargo(state, salvage):
            state["cargo"]["scrap"] += salvage
            display_text(f"You recover {salvage} scrap from a shattered buoy and mark nearby routes.", config)
        else:
            state["credits"] += 5
            display_text("Your hold is full, so you only salvage encrypted nav data worth 5 credits.", config)
        state["flags"]["visited_signal"] = True
    else:
        state["fuel"] = max(0, int(state.get("fuel", 0)) - 1)
        state["credits"] += 2
        display_text("You save time but miss salvage. A broker later pays 2 credits for your passive scans.", config)

    state.setdefault("encounters_seen", []).append("starter_signal")
