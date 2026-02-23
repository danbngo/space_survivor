from __future__ import annotations


DEFAULT_UNLOCKED_MENUS = ["computer", "options"]


def _clean_unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        ordered.append(value)
    return ordered


def ensure_unlock_tracking(state: dict) -> None:
    unlocked = state.get("unlocked_menus", list(DEFAULT_UNLOCKED_MENUS))
    used = state.get("used_menus", [])
    discovered = state.get("discovered_item_types", [])

    if not isinstance(unlocked, list):
        unlocked = list(DEFAULT_UNLOCKED_MENUS)
    if not isinstance(used, list):
        used = []
    if not isinstance(discovered, list):
        discovered = []

    if "computer" not in unlocked:
        unlocked.insert(0, "computer")
    if "options" not in unlocked:
        unlocked.append("options")

    state["unlocked_menus"] = _clean_unique([str(item) for item in unlocked])
    state["used_menus"] = _clean_unique([str(item) for item in used])
    state["discovered_item_types"] = _clean_unique([str(item) for item in discovered])


def is_menu_unlocked(state: dict, menu_id: str) -> bool:
    ensure_unlock_tracking(state)
    return menu_id in state["unlocked_menus"]


def unlock_menu(state: dict, menu_id: str) -> bool:
    ensure_unlock_tracking(state)
    if menu_id in state["unlocked_menus"]:
        return False
    state["unlocked_menus"].append(menu_id)
    return True


def mark_menu_used(state: dict, menu_id: str) -> None:
    ensure_unlock_tracking(state)
    if menu_id not in state["used_menus"]:
        state["used_menus"].append(menu_id)


def is_menu_new(state: dict, menu_id: str) -> bool:
    ensure_unlock_tracking(state)
    return menu_id in state["unlocked_menus"] and menu_id not in state["used_menus"]


def register_item_type_discovered(state: dict, item_type: str) -> bool:
    ensure_unlock_tracking(state)
    if item_type in state["discovered_item_types"]:
        return False
    state["discovered_item_types"].append(item_type)
    return True


def total_item_count(state: dict) -> int:
    inventory = state.get("inventory", {})
    if not isinstance(inventory, dict):
        return 0
    return sum(int(amount) for amount in inventory.values())


def has_any_items(state: dict) -> bool:
    return total_item_count(state) > 0


def maybe_unlock_inventory_menu(state: dict) -> bool:
    if has_any_items(state):
        return unlock_menu(state, "inventory")
    return False
