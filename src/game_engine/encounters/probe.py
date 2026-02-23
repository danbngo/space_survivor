from __future__ import annotations

import random

from ..screens import choose_save_to_load, prompt_save_name
from ..storage.save_store import load_game, save_game
from ..ui import display_text, prompt_choice, wait_for_enter
from ..gameplay.progression import can_add_cargo, ensure_campaign_defaults, revealed_stat_lines


def is_available(state: dict) -> bool:
    return True


def _item_count(state: dict) -> int:
    inventory = state.get("inventory", {})
    return sum(int(amount) for amount in inventory.values())


def _show_inventory(state: dict, config) -> bool:
    kits = int(state["inventory"].get("repair_kit", 0))
    while True:
        display_text("== INVENTORY ==", config, style="title")
        display_text(f"Repair Kit x{kits}", config)
        display_text(f"Items: {_item_count(state)}/{int(state.get('item_capacity', 5))}", config)
        display_text("1) Use Repair Kit", config, style="menu")
        display_text("0) Back", config, style="menu")
        choice = prompt_choice({"1", "0"}, config)
        if choice == "0":
            return False
        if kits <= 0:
            display_text("No repair kits left.", config, style="error")
            wait_for_enter(config)
            return False

        repair = random.randint(5, 10)
        current_hull = int(state.get("hull", 0))
        max_hull = int(state.get("max_hull", current_hull))
        state["hull"] = min(max_hull, current_hull + repair)
        state["inventory"]["repair_kit"] = kits - 1
        display_text(f"Used Repair Kit. Restored {repair} hull.", config)
        return True


def _show_computer(state: dict, config) -> None:
    pages = state.get("computer_pages")
    if not isinstance(pages, list) or not pages:
        pages = [
            {
                "title": "Ship Status",
                "lines": revealed_stat_lines(state),
            }
        ]

    if len(pages) == 1:
        page = pages[0]
        display_text(str(page.get("title", "Ship Status")), config, style="title")
        for line in page.get("lines", []):
            display_text(str(line), config)
        wait_for_enter(config, message="\nPress any key to continue...")
        return

    while True:
        display_text("== COMPUTER ==", config, style="title")
        valid_choices = {"0"}
        for index, page in enumerate(pages, start=1):
            key = str(index)
            valid_choices.add(key)
            display_text(f"{key}) {page.get('title', f'Screen {index}')}", config, style="menu")
        display_text("0) Back", config, style="menu")
        choice = prompt_choice(valid_choices, config)
        if choice == "0":
            return

        page = pages[int(choice) - 1]
        display_text(str(page.get("title", "Screen")), config, style="title")
        for line in page.get("lines", []):
            display_text(str(line), config)
        wait_for_enter(config, message="\nPress any key to continue...")


def _show_options(state: dict, config) -> str:
    while True:
        display_text("== OPTIONS ==", config, style="title")
        display_text("1) Save", config, style="menu")
        display_text("2) Load", config, style="menu")
        display_text("3) Return to Title", config, style="menu")
        display_text("0) Back", config, style="menu")
        choice = prompt_choice({"1", "2", "3", "0"}, config)

        if choice == "0":
            return "back"

        if choice == "1":
            target_name = prompt_save_name(config, state.get("save_name", "quicksave"))
            if target_name is None:
                continue
            state["save_name"] = target_name
            if save_game(state):
                display_text("Game saved.", config)
            else:
                display_text("Save slots full. Use an existing save name.", config, style="error")
            wait_for_enter(config)
            continue

        if choice == "2":
            target_save = choose_save_to_load(config)
            if target_save is None:
                continue
            loaded = load_game(target_save)
            if loaded is None:
                display_text("No save file found.", config, style="error")
                wait_for_enter(config)
                continue
            loaded_state = ensure_campaign_defaults(loaded)
            state.clear()
            state.update(loaded_state)
            display_text("Loaded save. Returning to encounter.", config)
            wait_for_enter(config)
            return "back"

        return "title"


def _probe_ramming_damage() -> int:
    if random.random() < 0.50:
        return 0
    return random.randint(1, 5)


def _probe_attack_player(state: dict, config) -> None:
    damage = _probe_ramming_damage()
    if damage <= 0:
        display_text("The probe attempts to ram, but misses.", config)
        return
    state["hull"] = max(0, int(state.get("hull", 0)) - damage)
    display_text(f"The probe rams your ship for {damage} damage.", config, style="error")


def _player_ram_probe(probe: dict, config) -> bool:
    damage = _probe_ramming_damage()
    if damage <= 0:
        display_text("You attempt to ram, but miss.", config)
        return False
    probe["hull"] = max(0, int(probe.get("hull", 0)) - damage)
    display_text(f"You ram the probe for {damage} damage.", config)
    return True


def _roll_probe_drop(state: dict, config) -> None:
    if random.random() >= 0.50:
        return
    if can_add_cargo(state, 1):
        state["inventory"]["repair_kit"] = int(state["inventory"].get("repair_kit", 0)) + 1
        display_text("The probe drops a Repair Kit.", config)
    else:
        display_text("The probe drops a Repair Kit, but your inventory is full.", config)


def run(state: dict, config) -> str:
    ensure_campaign_defaults(state)
    probe = {
        "hull": 5,
        "hostile": random.random() < 0.50,
    }

    display_text("== ENCOUNTER: PROBE ==", config, style="title")
    if probe["hostile"]:
        display_text("A probe sweeps your hull with active targeting. Hostile contact.", config)
    else:
        display_text("A probe drifts nearby. It has not marked you as a threat.", config)

    while True:
        if int(state.get("hull", 0)) <= 0:
            return "continue"

        if probe["hostile"] and probe["hull"] > 0:
            _probe_attack_player(state, config)
            if int(state.get("hull", 0)) <= 0:
                return "continue"

        display_text("", config)
        display_text(f"Ship Hull: {int(state['hull'])}/{int(state['max_hull'])}", config)
        display_text(f"Probe Hull: {int(probe['hull'])}/5", config)

        if probe["hostile"]:
            display_text("1) Ram", config, style="menu")
            display_text("2) Flee", config, style="menu")
            valid_choices = {"1", "2", "9", "0"}
        else:
            display_text("1) Ignore probe", config, style="menu")
            display_text("2) Ram (turn hostile)", config, style="menu")
            valid_choices = {"1", "2", "9", "0"}

        if _item_count(state) > 0:
            display_text("8) Inventory", config, style="menu")
            valid_choices.add("8")

        display_text("9) Computer", config, style="menu")
        display_text("0) Options", config, style="menu")

        choice = prompt_choice(valid_choices, config)

        if choice == "9":
            _show_computer(state, config)
            continue

        if choice == "0":
            option_result = _show_options(state, config)
            if option_result == "title":
                return "title"
            continue

        if choice == "8":
            _show_inventory(state, config)
            continue

        if not probe["hostile"] and choice == "1":
            display_text("You let the probe pass and continue onward.", config)
            return "continue"

        if choice == "2" and probe["hostile"]:
            if random.random() < 0.50:
                display_text("You break contact and flee the encounter.", config)
                return "continue"
            display_text("Flee failed. The probe keeps pace.", config, style="error")
            continue

        if choice == "2" and not probe["hostile"]:
            probe["hostile"] = True
            _player_ram_probe(probe, config)
        elif choice == "1" and probe["hostile"]:
            _player_ram_probe(probe, config)

        if probe["hull"] <= 0:
            display_text("Probe destroyed.", config)
            _roll_probe_drop(state, config)
            return "continue"
