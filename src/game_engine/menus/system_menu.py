from ..config import EngineConfig
from ..ui import display_text, prompt_choice, render_menu_two_columns


def system_menu(state: dict, config: EngineConfig) -> str:
    in_battle = bool(state.get("current_enemies"))
    room = int(state["room"])
    rooms_in_floor = int(state["rooms_in_floor"])
    chest = state.get("room_chests", {}).get(str(room))
    chest_available = bool(chest and not chest.get("opened", False))
    door = state.get("room_doors", {}).get(str(room))
    door_available = bool(door and not door.get("opened", False))
    shop = state.get("room_shops", {}).get(str(room))
    shop_available = bool(shop)

    display_text("Dungeon Room", config, style="title")
    display_text(
        f"Floor {state['floor']}/{state.get('floor_target', 10)} | Room {state['room']}/{state['rooms_in_floor']}",
        config,
    )
    display_text(f"Day: {state['day']} | Level: {state['level']} | EXP: {state['exp']}/{state['next_level_cost']}", config)
    display_text(
        f"HP: {state['health']}/{state['max_health']} | EN: {state['energy']}/{state['max_energy']} | Gold: {state['gold']}",
        config,
    )
    display_text(f"Hunger: {state.get('hunger', 0)}/{state.get('max_hunger', 100)}", config)
    inv_stacks = sum(1 for _, count in state.get("inventory", {}).items() if int(count) > 0)
    inv_gear = len(state.get("gear_inventory", []))
    display_text(f"Inventory slots: {inv_stacks + inv_gear}/10", config)
    display_text(f"Room exits: back {'yes' if room > 1 else 'no'} | forward {'yes' if room < rooms_in_floor else 'stairs'}", config)
    if in_battle:
        display_text(f"Enemies present: {len(state['current_enemies'])}", config, style="error")
        far_count = sum(1 for enemy in state["current_enemies"] if enemy.get("health", 0) > 0 and enemy.get("distance") == "far")
        if far_count > 0:
            display_text(f"Far enemies: {far_count}", config)
    if chest_available:
        display_text(f"Chest present (Lv {chest['level']}).", config)
    if door_available:
        display_text("Closed door to next room present.", config)
    if shop_available:
        display_text("A shop is open here.", config)
    if state.get("active_summon"):
        summon = state["active_summon"]
        display_text(f"Summon: {summon['name']} ({summon['health']}/{summon['max_health']})", config)

    options: list[str] = [
        "Character",
        "Inventory",
        "Equipment",
        "Drop Item",
        "Next Room",
    ]
    if room > 1:
        options.append("Retreat")
    if chest_available:
        options.append("Open Chest")
    if door_available:
        options.append("Open Door")
    if shop_available:
        options.append("Shop")
    if in_battle:
        options.extend(["Advance", "Attack", "Spell"])

    mapping = render_menu_two_columns(options, config)
    return options[mapping[prompt_choice(mapping.keys(), config)]]
