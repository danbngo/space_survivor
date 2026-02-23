from ..config import EngineConfig
from ..scoring import calculate_score, score_rank
from ..ui import display_text, wait_for_enter


def show_character_menu(state: dict, config: EngineConfig) -> None:
    score = calculate_score(state)
    equipment = state.get("equipment", {})

    def slot_text(slot: str) -> str:
        gear = equipment.get(slot)
        return gear["name"] if gear else "(empty)"

    ac = 0
    mr = 0
    evasion = int(state.get("evasion", 0))
    for slot, gear in equipment.items():
        if not gear:
            continue
        rating = int(gear.get("rating", 0))
        if slot == "body" and gear.get("defense") in {"ac", "mr"}:
            rating *= 2
        if slot == "cloak" and gear.get("defense") == "evasion":
            rating *= 2
        if gear.get("defense") == "ac":
            ac += rating
        elif gear.get("defense") == "mr":
            mr += rating
        elif gear.get("defense") == "evasion":
            evasion += rating
        elif gear.get("kind") == "weapon" and gear.get("weapon_type") == "shield":
            ac += rating

    display_text("Character Sheet", config, style="title")
    display_text(
        f"Adventurer: {state.get('adventurer_name', state.get('captain_name', 'Adventurer'))}",
        config,
    )
    display_text(
        f"Race: {state.get('race_name', 'human').title()} | Class: {state.get('class_name', 'adventurer').title()}",
        config,
    )
    display_text(f"HP: {state['health']}/{state['max_health']} | EN: {state['energy']}/{state['max_energy']}", config)
    display_text(f"Hunger: {state.get('hunger', 0)}/{state.get('max_hunger', 100)}", config)
    display_text(
        f"STR: {state['strength']} | DEX: {state['dexterity']} | INT: {state['intelligence']} | PER: {state.get('perception', 10)}",
        config,
    )
    display_text(f"AC: {ac} | MR: {mr} | EVA: {evasion}", config)
    display_text(f"Gold: {state['gold']}", config)
    display_text(f"Day: {state['day']} | Floor: {state['floor']} | Room: {state['room']}/{state['rooms_in_floor']}", config)
    display_text(f"Level: {state['level']} | EXP: {state['exp']}/{state['next_level_cost']}", config)
    display_text(f"Rooms Cleared: {state.get('rooms_cleared', 0)}", config)
    display_text(f"Head: {slot_text('head')} | Body: {slot_text('body')}", config)
    display_text(f"Wrists: {slot_text('wrists')} | Feet: {slot_text('feet')}", config)
    display_text(f"Cloak: {slot_text('cloak')}", config)
    display_text(f"L.Hand: {slot_text('l_hand')} | R.Hand: {slot_text('r_hand')}", config)
    display_text(f"Score: {score}", config)
    display_text(f"Rank: {score_rank(score)}", config)
    wait_for_enter(config)
