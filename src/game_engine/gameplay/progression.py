from __future__ import annotations

from .unlocks import ensure_unlock_tracking, has_any_items, maybe_unlock_inventory_menu


STAT_LABELS: dict[str, str] = {
    "fuel": "Fuel",
    "hull": "Hull",
    "max_hull": "Max Hull",
}


DEFAULT_REVEALED_STATS = ["hull"]


def ensure_campaign_defaults(state: dict) -> dict:
    state.setdefault("game_name", "Space Survivor")
    state.setdefault("captain_name", state.get("adventurer_name", "Unknown Pilot"))
    state.setdefault("ship_name", "Tin Finch")
    state.setdefault("day", 1)

    state.setdefault("fuel", 3)
    state.setdefault("hull", 10)
    state.setdefault("max_hull", 10)
    state.setdefault("inventory", {"repair_kit": 0})
    state.setdefault("item_capacity", 5)

    state.setdefault("visible_stats", list(DEFAULT_REVEALED_STATS))
    state.setdefault("encounters_seen", [])
    state.setdefault("flags", {})
    state.setdefault("save_name", "quicksave")
    state.setdefault("saved_at", "")

    if not isinstance(state.get("inventory"), dict):
        state["inventory"] = {"repair_kit": 0}
    state["inventory"].setdefault("repair_kit", 0)

    ensure_unlock_tracking(state)
    if has_any_items(state):
        maybe_unlock_inventory_menu(state)

    if not isinstance(state.get("visible_stats"), list):
        state["visible_stats"] = list(DEFAULT_REVEALED_STATS)

    return state


def reveal_stat(state: dict, stat_key: str) -> None:
    stats = state.setdefault("visible_stats", list(DEFAULT_REVEALED_STATS))
    if stat_key not in stats:
        stats.append(stat_key)


def revealed_stat_lines(state: dict) -> list[str]:
    ensure_campaign_defaults(state)
    lines: list[str] = []

    for key in state["visible_stats"]:
        if key == "hull":
            value = f"{int(state.get('hull', 0))}/{int(state.get('max_hull', 0))}"
        else:
            value = state.get(key, "?")

        label = STAT_LABELS.get(key, key.replace("_", " ").title())
        lines.append(f"{label}: {value}")

    return lines


def cargo_used(state: dict) -> int:
    ensure_campaign_defaults(state)
    inventory = state.get("inventory", {})
    return sum(int(amount) for amount in inventory.values())


def can_add_cargo(state: dict, amount: int = 1) -> bool:
    used = cargo_used(state)
    capacity = int(state.get("item_capacity", 0))
    return used + amount <= capacity
