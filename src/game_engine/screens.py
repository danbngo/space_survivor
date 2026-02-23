from textwrap import shorten

from .config import EngineConfig
from .constants import DEFAULT_SAVE_NAME, MAX_SAVE_SLOTS
from .storage.save_store import list_save_paths, sanitize_save_name, save_label, save_summaries
from .ui import (
    clear_screen,
    display_longform_text,
    display_text,
    prompt_choice,
    prompt_amount,
    render_menu,
    render_menu_two_columns,
    wait_for_enter,
)


def show_title(config: EngineConfig) -> str:
    display_text("== SPACE SURVIVOR ==", config, style="title")
    options = ["New Game", "Continue", "Quit"]
    mapping = render_menu_two_columns(options, config)
    choice = prompt_choice(mapping.keys(), config)
    return options[mapping[choice]]


def show_new_game_intro(config: EngineConfig) -> None:
    display_longform_text(
        [
            "You wake to silence and a blinking cockpit panel. Your ship is small, underpowered, and mostly held together by patchwork welds.",
            "At first, only the most basic readouts are visible. As you explore and survive encounters, more systems and stats reveal themselves.",
            "Gather resources, sell what you can, and keep this ship flying one day at a time.",
        ],
        config,
        title="Prologue",
    )
    wait_for_enter(config, message="\nPress any key to enter the cockpit...")


def choose_character_class(config: EngineConfig) -> str:
    display_text("Choose Class", config, style="title")
    display_text("Warrior: high HP/STR, low energy, weapon-heavy start.", config)
    display_text("Thief: high DEX, cloak specialist.", config)
    display_text("Mage: high energy/INT, wand or quarterstaff caster.", config)
    display_text("Cleric: balanced STR/INT with mace and healing focus.", config)
    display_text("Ranger: DEX/PER archer with summon support.", config)
    options = ["Warrior", "Thief", "Mage", "Cleric", "Ranger"]
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    return selected.lower()


def choose_character_race(config: EngineConfig) -> str:
    display_text("Choose Race", config, style="title")
    display_text("Human: all earned EXP is doubled.", config)
    display_text("Orc: physical attacks scale up as HP gets lower.", config)
    display_text("Elf: innate +10 evasion.", config)
    display_text("Undead: no hunger gain, but cannot consume rations.", config)
    options = ["Human", "Orc", "Elf", "Undead"]
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    return selected.lower()


def ask_adventurer_name(config: EngineConfig) -> str:
    display_text("Captain Setup", config, style="title")
    display_text("Enter captain name (blank = Unknown Pilot)", config)
    display_text("", config)
    raw = input("Captain name: ").strip()
    clear_screen()
    if not raw:
        return "Unknown Pilot"
    return raw[:32]


def prompt_save_name(config: EngineConfig, current_name: str | None = None) -> str | None:
    all_paths = list_save_paths()
    default_name = sanitize_save_name(current_name or DEFAULT_SAVE_NAME)
    while True:
        display_text("Save Game", config, style="title")
        display_text(f"Save slots used: {len(all_paths)}/{MAX_SAVE_SLOTS}", config)
        display_text(f"Default name: {default_name}", config)
        display_text("Enter save name (blank = default, 0 = cancel)", config)
        raw = input("Save name: ").strip()
        if raw == "0":
            return None
        chosen = sanitize_save_name(raw or default_name)
        existing_names = {path.stem for path in all_paths}
        if chosen not in existing_names and len(existing_names) >= MAX_SAVE_SLOTS:
            display_text("Save limit reached (max 5). Use an existing name.", config, style="error")
            wait_for_enter(config)
            continue
        return chosen


def choose_save_to_load(config: EngineConfig) -> str | None:
    summaries = save_summaries()
    if not summaries:
        return None
    display_text("Load Game", config, style="title")
    options = [save_label(summary) for summary in summaries]
    options.append("Back")
    mapping = render_menu(options, config)
    back_key = next(key for key, index in mapping.items() if options[index] == "Back")
    selected_index = mapping[
        prompt_choice(
            mapping.keys(),
            config,
            esc_choice=back_key,
        )
    ]
    if selected_index == len(options) - 1:
        return None
    return summaries[selected_index]["name"]


def ask_positive_int(config: EngineConfig, prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        if not raw.isdigit():
            display_text("Enter a whole number.", config, style="error")
            continue
        value = int(raw)
        if value < 1:
            display_text("Enter a value >= 1.", config, style="error")
            continue
        return value
