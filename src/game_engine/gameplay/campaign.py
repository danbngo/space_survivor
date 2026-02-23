from __future__ import annotations

from ..config import EngineConfig
from ..constants import DEFAULT_SAVE_NAME
from ..encounters.registry import run_encounter
from ..screens import ask_adventurer_name, choose_save_to_load, prompt_save_name, show_new_game_intro, show_title
from ..storage.save_store import load_game, save_game
from ..ui import display_text, prompt_choice, wait_for_enter
from .progression import ensure_campaign_defaults, revealed_stat_lines


def make_new_campaign_state() -> dict:
    return ensure_campaign_defaults(
        {
            "game_name": "Space Survivor",
            "captain_name": "Unknown Pilot",
            "ship_name": "Tin Finch",
            "day": 1,
            "fuel": 3,
            "hull": 10,
            "max_hull": 10,
            "inventory": {"repair_kit": 1},
            "item_capacity": 5,
            "visible_stats": ["hull"],
            "encounters_seen": [],
            "flags": {},
            "save_name": DEFAULT_SAVE_NAME,
            "saved_at": "",
        }
    )


def _is_campaign_over(state: dict) -> bool:
    return int(state.get("hull", 0)) <= 0


def _item_count(state: dict) -> int:
    inventory = state.get("inventory", {})
    if not isinstance(inventory, dict):
        return 0
    return sum(int(amount) for amount in inventory.values())


def _show_inventory(state: dict, config: EngineConfig) -> None:
    while True:
        kits = int(state.get("inventory", {}).get("repair_kit", 0))
        display_text("== INVENTORY ==", config, style="title")
        display_text(f"Repair Kit x{kits}", config)
        display_text(f"Items: {_item_count(state)}/{int(state.get('item_capacity', 5))}", config)
        display_text("1) Use Repair Kit", config, style="menu")
        display_text("0) Back", config, style="menu")
        choice = prompt_choice({"1", "0"}, config)

        if choice == "0":
            return

        if kits <= 0:
            display_text("No repair kits left.", config, style="error")
            wait_for_enter(config)
            continue

        import random

        repair = random.randint(5, 10)
        current_hull = int(state.get("hull", 0))
        max_hull = int(state.get("max_hull", current_hull))
        state["hull"] = min(max_hull, current_hull + repair)
        state["inventory"]["repair_kit"] = kits - 1
        display_text(f"Used Repair Kit. Restored {repair} hull.", config)
        wait_for_enter(config)


def _show_computer(state: dict, config: EngineConfig) -> None:
    display_text("Ship Status", config, style="title")
    for line in revealed_stat_lines(state):
        display_text(line, config)
    wait_for_enter(config, message="\nPress any key to continue...")


def _show_options(state: dict, config: EngineConfig) -> str:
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
            target_name = prompt_save_name(config, state.get("save_name", DEFAULT_SAVE_NAME))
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
            display_text("Loaded save.", config)
            wait_for_enter(config)
            return "back"

        return "title"


def _post_encounter_pause(state: dict, config: EngineConfig) -> str:
    while True:
        display_text("== JOURNEY PAUSED ==", config, style="title")
        display_text("1) Continue", config, style="menu")
        valid_choices = {"1", "9", "0"}
        if _item_count(state) > 0:
            display_text("8) Inventory", config, style="menu")
            valid_choices.add("8")
        display_text("9) Computer", config, style="menu")
        display_text("0) Options", config, style="menu")

        choice = prompt_choice(valid_choices, config)
        if choice == "1":
            return "continue"
        if choice == "8":
            _show_inventory(state, config)
            continue
        if choice == "9":
            _show_computer(state, config)
            continue
        option_result = _show_options(state, config)
        if option_result == "title":
            return "title"


def run_campaign_loop(state: dict, config: EngineConfig) -> None:
    ensure_campaign_defaults(state)

    while True:
        encounter_result = run_encounter(state, config)
        save_game(state)
        if encounter_result == "title":
            return

        pause_result = _post_encounter_pause(state, config)
        if pause_result == "title":
            save_game(state)
            return

        state["day"] = int(state.get("day", 1)) + 1

        if _is_campaign_over(state):
            display_text("Your ship breaks apart in the void.", config, style="error")
            save_game(state)
            wait_for_enter(config)
            return


def _start_new_game(config: EngineConfig) -> dict:
    state = make_new_campaign_state()
    show_new_game_intro(config)
    state["captain_name"] = ask_adventurer_name(config)
    return state


def run_space_survivor() -> None:
    config = EngineConfig()

    while True:
        selection = show_title(config)

        if selection == "Quit":
            display_text("Session ended.", config, style="prompt")
            return

        if selection == "Continue":
            target_save = choose_save_to_load(config)
            if target_save is None:
                display_text("No save selected.", config)
                wait_for_enter(config)
                continue
            loaded = load_game(target_save)
            if loaded is None:
                display_text("No save file found.", config, style="error")
                wait_for_enter(config)
                continue
            state = ensure_campaign_defaults(loaded)
        else:
            state = _start_new_game(config)

        try:
            run_campaign_loop(state, config)
        except KeyboardInterrupt:
            save_game(state)
            display_text("Panic save complete.", config, style="prompt")
            wait_for_enter(config)
