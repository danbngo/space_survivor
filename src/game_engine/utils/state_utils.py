from __future__ import annotations

from ..constants import DEFAULT_SAVE_NAME


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def sum_cargo(values: dict[str, int]) -> int:
    return sum(int(amount) for amount in values.values())


def default_module_state() -> dict[str, bool]:
    return {}


def normalize_loaded_state(state: dict) -> dict:
    state.setdefault("game_name", "Space Survivor")
    if "captain_name" not in state:
        state["captain_name"] = state.get("adventurer_name", "Unknown Pilot")
    state.pop("adventurer_name", None)

    state.setdefault("ship_name", "Tin Finch")
    state.setdefault("save_name", DEFAULT_SAVE_NAME)
    state.setdefault("saved_at", "")

    state.setdefault("day", 1)
    state.setdefault("fuel", 3)
    state.setdefault("hull", int(state.get("health", 10)))
    state.setdefault("max_hull", int(state.get("max_health", max(10, int(state.get("hull", 10))))))
    state.setdefault("inventory", {"repair_kit": 1})
    if not isinstance(state.get("inventory"), dict):
        state["inventory"] = {"repair_kit": 1}
    state["inventory"].setdefault("repair_kit", 0)

    state.setdefault("item_capacity", 5)
    state.setdefault("visible_stats", ["hull"])
    if not isinstance(state.get("visible_stats"), list):
        state["visible_stats"] = ["hull"]
    state.setdefault("encounters_seen", [])
    state.setdefault("flags", {})

    state.pop("systems", None)
    state.pop("ship", None)
    state.pop("ship_base", None)
    state.pop("cargo", None)
    state.pop("modules", None)
    state.pop("hull_current", None)
    state.pop("shields_current", None)
    state.pop("current_system", None)
    state.pop("current_planet", None)
    state.pop("visited_systems", None)
    state.pop("next_system_id", None)
    state.pop("illegal_goods", None)
    state.pop("credits", None)
    state.pop("cargo_capacity", None)
    state.pop("crew", None)
    state.pop("max_days", None)
    state.pop("bounty", None)
    state.pop("dungeon_depth", None)
    state.pop("floor_target", None)
    state.pop("floor", None)
    state.pop("room", None)
    state.pop("rooms_in_floor", None)
    state.pop("cleared_rooms", None)
    state.pop("health", None)
    state.pop("max_health", None)
    state.pop("energy", None)
    state.pop("max_energy", None)
    state.pop("hunger", None)
    state.pop("max_hunger", None)
    state.pop("strength", None)
    state.pop("dexterity", None)
    state.pop("intelligence", None)
    state.pop("perception", None)
    state.pop("evasion", None)
    state.pop("gold", None)
    state.pop("level", None)
    state.pop("exp", None)
    state.pop("level_ups_done", None)
    state.pop("next_level_cost", None)
    state.pop("floors_cleared", None)
    state.pop("rooms_cleared", None)
    state.pop("won", None)
    state.pop("known_spells", None)
    state.pop("current_enemies", None)
    state.pop("room_chests", None)
    state.pop("room_doors", None)
    state.pop("room_encounters", None)
    state.pop("room_shops", None)
    state.pop("room_ground_items", None)
    state.pop("active_summon", None)
    state.pop("equipment", None)
    state.pop("gear_inventory", None)
    state.pop("next_gear_id", None)
    state.pop("class_name", None)
    state.pop("race_name", None)

    return state
