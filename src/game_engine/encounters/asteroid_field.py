from __future__ import annotations

import random

from ..gameplay.progression import can_add_cargo, reveal_stat
from ..ui import display_longform_text, display_text, prompt_choice, render_menu


def is_available(state: dict) -> bool:
    return "starter_signal" in state.get("encounters_seen", [])


def run(state: dict, config) -> None:
    display_longform_text(
        [
            "A dense asteroid field tumbles ahead. Passive scans show mineral traces but the route is unstable.",
            "You can punch through for ore, skim the edge for safer scrap, or burn fuel to avoid it entirely.",
        ],
        config,
        title="Asteroid Run",
    )

    options = [
        "Mine the dense core (risky)",
        "Skim the edge (safer)",
        "Detour around it",
    ]
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]

    reveal_stat(state, "max_hull")
    reveal_stat(state, "food")

    if selected == "Mine the dense core (risky)":
        ore_found = random.randint(1, 3)
        hull_loss = random.randint(0, 3)
        state["hull"] = max(0, int(state.get("hull", 0)) - hull_loss)
        if can_add_cargo(state, ore_found):
            state["cargo"]["ore"] += ore_found
            display_text(f"You harvest {ore_found} ore. Hull takes {hull_loss} damage.", config)
        else:
            state["credits"] += ore_found * 4
            display_text(f"No cargo room. You process samples remotely and gain {ore_found * 4} credits.", config)
    elif selected == "Skim the edge (safer)":
        scrap_found = random.randint(1, 2)
        hull_loss = random.randint(0, 1)
        state["hull"] = max(0, int(state.get("hull", 0)) - hull_loss)
        if can_add_cargo(state, scrap_found):
            state["cargo"]["scrap"] += scrap_found
            display_text(f"You collect {scrap_found} scrap with only {hull_loss} hull damage.", config)
        else:
            state["credits"] += scrap_found * 3
            display_text(f"Cargo full. You sell telemetry for {scrap_found * 3} credits.", config)
    else:
        state["fuel"] = max(0, int(state.get("fuel", 0)) - 1)
        display_text("You avoid danger but spend 1 fuel rerouting.", config)
