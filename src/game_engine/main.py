import random

from .config import EngineConfig
from .constants import (
    ARMOR_LIBRARY,
    BEDROLL_DAY_COST,
    CHEST_GEAR_CHANCE,
    CHEST_GOLD_MIN,
    CHEST_GOLD_PER_LEVEL_MAX,
    CHEST_ITEMS_MAX,
    CHEST_ITEMS_MIN,
    CHEST_ITEM_POOL,
    CHEST_LOCK_CHANCE,
    CHEST_SPAWN_CHANCE,
    CHEST_TRAP_CHANCE,
    CHEST_TRAP_DAMAGE_MIN,
    DEFAULT_SAVE_NAME,
    DOOR_SPAWN_CHANCE,
    DOOR_TRAP_CHANCE,
    EVASION_MAX_CHANCE,
    ENERGY_POTION_MAX,
    ENERGY_POTION_MIN,
    FLOOR_CLEAR_DAY_COST,
    FLOOR_TARGET,
    GEAR_PRICE_BASE,
    GEAR_PRICE_PER_RATING,
    HUNGER_ROOM_TICK_MAX,
    HUNGER_ROOM_TICK_MIN,
    HUNGER_STARVE_DAMAGE_MAX,
    HUNGER_STARVE_DAMAGE_MIN,
    HP_POTION_MAX,
    HP_POTION_MIN,
    ITEM_LIBRARY,
    INVENTORY_SLOT_LIMIT,
    LEVEL_UP_BASE_COST,
    LEVEL_UP_STAT_GAIN,
    LEVEL_UP_VITAL_GAIN,
    MONSTER_GOLD_DROP_CHANCE,
    MONSTER_GEAR_DROP_CHANCE,
    MONSTER_ITEM_DROP_CHANCE,
    MONSTER_LIBRARY,
    MONSTER_MOVE_BLOCK_CHANCE,
    MONSTER_WEAPON_SPAWN_CHANCE,
    MAX_HUNGER,
    ENEMY_DISTANCE_NEAR_CHANCE,
    PLAYER_EQUIPMENT_SLOTS,
    RATION_RESTORE_MAX,
    RATION_RESTORE_MIN,
    ROOM_MONSTER_CHANCE,
    ROOM_MONSTERS_MAX,
    ROOM_MONSTERS_MIN,
    ROOMS_PER_FLOOR_MAX,
    ROOMS_PER_FLOOR_MIN,
    SHOP_ROOM_CHANCE,
    SPELL_FIREBALL_MAIN_MAX,
    SPELL_FIREBALL_MAIN_MIN,
    SPELL_FIREBALL_SPLASH_MAX,
    SPELL_FIREBALL_SPLASH_MIN,
    SPELL_HEAL_MAX,
    SPELL_HEAL_MIN,
    SPELL_LIBRARY,
    SPELLBOOK_SPELL_MAP,
    SPELL_MAGIC_MISSILE_MAX,
    SPELL_MAGIC_MISSILE_MIN,
    SPELL_SUMMON_ANIMAL_COST,
    SPELL_TELEPORT_BACK_CHANCE,
    START_DAY,
    START_DEXTERITY,
    START_ENERGY,
    START_EVASION,
    START_EXP,
    START_GOLD,
    START_HEALTH,
    START_HUNGER,
    START_INTELLIGENCE,
    START_LEVEL,
    START_PERCEPTION,
    START_STRENGTH,
    SUMMON_WOLF_DEXTERITY,
    SUMMON_WOLF_HEALTH,
    SUMMON_WOLF_INTELLIGENCE,
    SUMMON_WOLF_PERCEPTION,
    SUMMON_WOLF_STRENGTH,
    WEAPON_LIBRARY,
)
from .errors import ScreenOverflowError
from .menus.character_menu import show_character_menu
from .menus.system_menu import system_menu
from .scoring import calculate_score, score_rank
from .gameplay.campaign import run_space_survivor
from .screens import (
    ask_adventurer_name,
    choose_character_class,
    choose_character_race,
    choose_save_to_load,
    prompt_save_name,
    show_new_game_intro,
    show_title,
)
from .storage.save_store import load_game, save_game
from .ui import display_text, prompt_choice, render_menu, wait_for_enter


def make_new_game_state() -> dict:
    rooms_in_floor = random.randint(ROOMS_PER_FLOOR_MIN, ROOMS_PER_FLOOR_MAX)
    return {
        "game_name": "Dungeon Crawler",
        "adventurer_name": "Adventurer",
        "save_name": DEFAULT_SAVE_NAME,
        "saved_at": "",
        "day": START_DAY,
        "floor_target": FLOOR_TARGET,
        "floor": 1,
        "room": 1,
        "rooms_in_floor": rooms_in_floor,
        "cleared_rooms": [],
        "health": START_HEALTH,
        "max_health": START_HEALTH,
        "energy": START_ENERGY,
        "max_energy": START_ENERGY,
        "hunger": START_HUNGER,
        "max_hunger": MAX_HUNGER,
        "strength": START_STRENGTH,
        "dexterity": START_DEXTERITY,
        "intelligence": START_INTELLIGENCE,
        "perception": START_PERCEPTION,
        "evasion": START_EVASION,
        "gold": START_GOLD,
        "level": START_LEVEL,
        "exp": START_EXP,
        "next_level_cost": LEVEL_UP_BASE_COST,
        "level_ups_done": 0,
        "floors_cleared": 0,
        "rooms_cleared": 0,
        "won": False,
        "inventory": {
            "hp_potion": 1,
            "energy_potion": 1,
            "ration": 1,
            "bedroll": 0,
        },
        "known_spells": ["heal"],
        "current_enemies": [],
        "room_chests": {},
        "room_doors": {},
        "room_encounters": {},
        "room_shops": {},
        "room_ground_items": {},
        "active_summon": None,
        "equipment": {slot: None for slot in PLAYER_EQUIPMENT_SLOTS},
        "gear_inventory": [],
        "next_gear_id": 1,
        "class_name": "adventurer",
        "race_name": "human",
    }


def game_over(state: dict) -> bool:
    return state["health"] <= 0 or bool(state.get("won", False))


def level_cost_for_level_up(level_ups_done: int) -> int:
    if level_ups_done <= 0:
        return LEVEL_UP_BASE_COST
    if level_ups_done == 1:
        return LEVEL_UP_BASE_COST * 2
    triangular = sum(range(1, level_ups_done + 1))
    return LEVEL_UP_BASE_COST * triangular


def make_enemy(template: dict, floor_level: int, *, distance_override: str | None = None) -> dict:
    base_ac = int(template.get("ac", 0))
    base_mr = int(template.get("mr", 0))
    tags = set(template.get("tags", []))
    weapon = None
    if bool(template.get("weapon_spawn", False)) and random.random() < MONSTER_WEAPON_SPAWN_CHANCE:
        weapon = make_gear_item(None, floor_level, prefer_weapon=True)

    if "immobile" in tags:
        has_magic = bool(template.get("spells", []))
        has_ranged_weapon = bool(weapon and weapon.get("can_hit_far", False))
        if not has_magic and not has_ranged_weapon:
            for _ in range(5):
                candidate = make_gear_item(None, floor_level, prefer_weapon=True)
                if candidate.get("can_hit_far", False) or candidate.get("damage_kind") == "magic":
                    weapon = candidate
                    break
    return {
        "name": template["name"],
        "health": int(template["health"]),
        "max_health": int(template["health"]),
        "energy": int(template["energy"]),
        "max_energy": int(template["energy"]),
        "strength": int(template["strength"]),
        "dexterity": int(template["dexterity"]),
        "intelligence": int(template["intelligence"]),
        "exp": int(template["exp"]),
        "max_gold": int(template["max_gold"]),
        "item_drops": list(template.get("item_drops", [])),
        "spells": list(template.get("spells", [])),
        "ai": template.get("ai", "melee"),
        "tags": list(tags),
        "perception": int(template.get("perception", 5)),
        "aware": False,
        "distance": distance_override or ("near" if random.random() < ENEMY_DISTANCE_NEAR_CHANCE else "far"),
        "ac": base_ac + random.randint(0, max(0, int(floor_level))),
        "mr": base_mr + random.randint(0, max(0, int(floor_level))),
        "weapon": weapon,
    }


def alive_enemies(state: dict) -> list[dict]:
    return [enemy for enemy in state.get("current_enemies", []) if enemy["health"] > 0]


def roll_stat(stat_value: int) -> int:
    return random.randint(1, max(1, int(stat_value)))


def skill_check(stat_value: int, difficulty: int) -> bool:
    return roll_stat(stat_value) > int(difficulty)


def player_defenses(state: dict) -> tuple[int, int, int]:
    ac = 0
    mr = 0
    evasion = int(state.get("evasion", 0))
    equipment = state.get("equipment", {})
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
    return ac, mr, evasion


def mitigation_roll(defense_value: int) -> int:
    if defense_value <= 0:
        return 0
    return random.randint(1, defense_value)


def apply_mitigated_damage(target: dict, raw_damage: int, damage_kind: str, *, ignore_armor: bool = False) -> tuple[int, int]:
    if "equipment" in target:
        target_ac, target_mr, target_evasion = player_defenses(target)
    else:
        target_ac = int(target.get("ac", 0))
        target_mr = int(target.get("mr", 0))
        target_evasion = int(target.get("evasion", 0))

    evade_chance = max(0, min(EVASION_MAX_CHANCE, target_evasion))
    if random.randint(1, 100) <= evade_chance:
        return 0, 0

    if damage_kind == "magic":
        defense_value = target_mr
    else:
        defense_value = 0 if ignore_armor else target_ac
    reduced_by = mitigation_roll(defense_value)
    applied = max(0, int(raw_damage) - reduced_by)
    target["health"] = max(0, int(target["health"]) - applied)
    return applied, reduced_by


def equipped_player_weapons(state: dict) -> list[dict]:
    equipment = state.get("equipment", {})
    weapons: list[dict] = []
    seen_ids: set[int] = set()
    for slot in ("l_hand", "r_hand"):
        gear = equipment.get(slot)
        if not gear or gear.get("kind") != "weapon":
            continue
        identifier = int(gear.get("id", -1))
        if identifier in seen_ids:
            continue
        seen_ids.add(identifier)
        weapons.append(gear)
    return weapons


def weapon_damage_multiplier(weapon: dict, target: dict) -> float:
    weapon_type = weapon.get("weapon_type", "")
    target_unaware = not bool(target.get("aware", False))
    target_far = target.get("distance", "near") == "far"

    if weapon_type == "dagger":
        return 4.0 if target_unaware else 0.5
    if weapon_type == "sword":
        return 1.5
    if weapon_type == "shield":
        return 0.25
    if weapon_type == "claymore":
        return 3.0
    if weapon_type == "bow":
        return 2.0 if target_far else 1.0
    if weapon_type == "greataxe":
        return 2.0
    if weapon_type == "quarterstaff":
        return 2.0 if target_far else 1.0
    return 1.0


def weapon_can_hit_target(weapon: dict, target: dict) -> bool:
    target_tags = set(target.get("tags", []))
    if "intangible" in target_tags and weapon.get("damage_kind") != "magic":
        return False
    if target.get("distance", "near") != "far":
        return True
    return bool(weapon.get("can_hit_far", False))


def weapon_ignores_armor(weapon: dict) -> bool:
    return weapon.get("weapon_type") == "mace"


def weapon_cleave_enabled(weapon: dict) -> bool:
    return weapon.get("weapon_type") in {"axe", "greataxe"}


def weapon_damage_kind(weapon: dict) -> str:
    return weapon.get("damage_kind", "physical")


def attack_stat_for_weapon(attacker: dict, weapon: dict | None) -> int:
    if weapon and bool(weapon.get("can_hit_far", False)):
        return int(attacker.get("perception", attacker.get("dexterity", 1)))
    return int(attacker.get("dexterity", 1))


def alert_other_enemies(state: dict, source_enemy: dict, config: EngineConfig) -> None:
    alerted = 0
    for enemy in state.get("current_enemies", []):
        if enemy is source_enemy or enemy.get("health", 0) <= 0:
            continue
        if enemy.get("aware", False):
            continue
        if "deaf" in set(enemy.get("tags", [])):
            continue
        enemy["aware"] = True
        alerted += 1
    if alerted > 0:
        display_text(f"{source_enemy['name']} alerts nearby enemies!", config, style="error")


def try_blind_enemy_counterattack(state: dict, config: EngineConfig, enemy: dict, player_weapon: dict) -> None:
    if enemy.get("health", 0) <= 0:
        return
    enemy_tags = set(enemy.get("tags", []))
    if "blind" not in enemy_tags:
        return
    if bool(player_weapon.get("can_hit_far", False)):
        return

    enemy_weapon = enemy.get("weapon")
    if enemy_weapon:
        enemy_roll = roll_stat(attack_stat_for_weapon(enemy, enemy_weapon))
        player_roll = roll_stat(state["dexterity"])
        if enemy_roll <= player_roll:
            display_text(f"{enemy['name']} flails in a blind counterattack and misses.", config)
            return

        potential = int(enemy["strength"]) + int(enemy_weapon.get("rating", 0))
        weapon_type = enemy_weapon.get("weapon_type")
        if weapon_type == "sword":
            mult = 1.5
        elif weapon_type == "shield":
            mult = 0.25
        elif weapon_type == "claymore":
            mult = 3.0
        elif weapon_type == "greataxe":
            mult = 2.0
        elif weapon_type in {"bow", "quarterstaff"} and enemy.get("distance", "near") == "far":
            mult = 2.0
        else:
            mult = 1.0

        final_potential = max(1, int(round(float(potential) * float(mult))))
        raw_damage = random.randint(1, final_potential)
        damage_kind = enemy_weapon.get("damage_kind", "physical")
        dealt, blocked = apply_mitigated_damage(
            state,
            raw_damage,
            damage_kind,
            ignore_armor=(weapon_type == "mace"),
        )
        display_text(
            f"{enemy['name']} counterattacks blindly with {enemy_weapon['name']} for {dealt} {damage_kind} (blocked {blocked}).",
            config,
            style="error",
        )
        return

    enemy_roll = roll_stat(enemy["dexterity"])
    player_roll = roll_stat(state["dexterity"])
    if enemy_roll <= player_roll:
        display_text(f"{enemy['name']} swings wildly and misses a blind counterattack.", config)
        return
    damage = roll_stat(enemy["strength"])
    dealt, blocked = apply_mitigated_damage(state, damage, "physical")
    display_text(
        f"{enemy['name']} lands a blind counterattack for {dealt} damage (blocked {blocked}).",
        config,
        style="error",
    )


def can_equip_gear(state: dict, gear: dict) -> tuple[bool, str | None]:
    if gear.get("kind") == "armor" and gear.get("defense") == "ac":
        if int(state.get("strength", 0)) < int(gear.get("rating", 0)):
            return False, "Not enough strength to equip this armor."
    return True, None


def trap_evaded(target: dict) -> bool:
    if "equipment" in target:
        _, _, evasion = player_defenses(target)
    else:
        evasion = int(target.get("evasion", 0))
    evade_chance = max(0, min(EVASION_MAX_CHANCE, int(evasion)))
    return random.randint(1, 100) <= evade_chance


def exp_multiplier_for_race(state: dict) -> int:
    return 2 if state.get("race_name") == "human" else 1


def orc_physical_damage_multiplier(state: dict) -> float:
    if state.get("race_name") != "orc":
        return 1.0
    max_health = max(1, int(state.get("max_health", 1)))
    health = max(0, int(state.get("health", max_health)))
    missing_ratio = (max_health - health) / max_health
    return min(2.0, 1.0 + missing_ratio)


def next_gear_id(state: dict) -> int:
    identifier = int(state.get("next_gear_id", 1))
    state["next_gear_id"] = identifier + 1
    return identifier


def inventory_slots_used(state: dict) -> int:
    stacked_consumables = sum(1 for _, count in state.get("inventory", {}).items() if int(count) > 0)
    gear_slots = len(state.get("gear_inventory", []))
    return stacked_consumables + gear_slots


def has_inventory_space_for_item(state: dict, item_id: str) -> bool:
    if int(state.get("inventory", {}).get(item_id, 0)) > 0:
        return True
    return inventory_slots_used(state) < INVENTORY_SLOT_LIMIT


def has_inventory_space_for_gear(state: dict) -> bool:
    return inventory_slots_used(state) < INVENTORY_SLOT_LIMIT


def item_value(item_id: str) -> int:
    return int(ITEM_LIBRARY.get(item_id, {}).get("base_value", 10))


def gear_value(gear: dict) -> int:
    rating = max(0, int(gear.get("rating", 0)))
    value = GEAR_PRICE_BASE + (rating * GEAR_PRICE_PER_RATING)
    if gear.get("kind") == "weapon" and int(gear.get("hands_required", 1)) >= 2:
        value *= 2
    if gear.get("kind") == "armor" and gear.get("slot") in {"body", "cloak"}:
        value *= 2
    return max(1, int(value))


def make_room_shop(state: dict) -> dict | None:
    if random.random() > SHOP_ROOM_CHANCE:
        return None

    level = max(1, int(state.get("floor", 1)))
    offers: list[dict] = []
    for _ in range(random.randint(1, 5)):
        if random.random() < CHEST_GEAR_CHANCE:
            gear = make_gear_item(None, level)
            offers.append({"kind": "gear", "gear": gear, "price": gear_value(gear)})
        else:
            item_id = random.choice(CHEST_ITEM_POOL)
            offers.append({"kind": "item", "item_id": item_id, "price": item_value(item_id)})

    return {"offers": offers}


def current_shop(state: dict) -> dict | None:
    key = str(state["room"])
    return state.setdefault("room_shops", {}).get(key)


def ensure_room_generated(state: dict, room_number: int) -> None:
    room_key = str(room_number)
    room_chests = state.setdefault("room_chests", {})
    room_doors = state.setdefault("room_doors", {})
    room_shops = state.setdefault("room_shops", {})
    room_encounters = state.setdefault("room_encounters", {})

    if room_key not in room_chests:
        room_chests[room_key] = make_room_chest(state)
    if room_key not in room_doors:
        room_doors[room_key] = make_room_door(state)
    if room_key not in room_shops:
        room_shops[room_key] = make_room_shop(state)

    if room_key in room_encounters:
        return

    if room_shops.get(room_key) is not None:
        room_encounters[room_key] = {"has_monsters": False, "entries": []}
        return

    eligible = [
        monster
        for monster in MONSTER_LIBRARY
        if int(monster["min_floor"]) <= int(state["floor"]) <= int(monster["max_floor"])
    ]

    if (not eligible) or (random.random() > ROOM_MONSTER_CHANCE):
        room_encounters[room_key] = {"has_monsters": False, "entries": []}
        return

    spawn_count = random.randint(ROOM_MONSTERS_MIN, ROOM_MONSTERS_MAX)
    entries = []
    for _ in range(spawn_count):
        entries.append(
            {
                "template": random.choice(eligible),
                "distance": "near" if random.random() < ENEMY_DISTANCE_NEAR_CHANCE else "far",
            }
        )
    room_encounters[room_key] = {"has_monsters": True, "entries": entries}


def describe_room_clairvoyance(state: dict, config: EngineConfig) -> None:
    current_room = int(state["room"])
    last_room = int(state["rooms_in_floor"])
    if current_room >= last_room:
        display_text("Clairvoyance shows no next room on this floor.", config)
        return

    next_room = current_room + 1
    ensure_room_generated(state, next_room)
    room_key = str(next_room)

    display_text(f"Clairvoyance reveals room {next_room}/{state['rooms_in_floor']}:", config, style="title")

    shop = state.get("room_shops", {}).get(room_key)
    if shop is not None:
        offer_count = len(shop.get("offers", []))
        display_text(f"- A shop is inside ({offer_count} offer(s)).", config)

    chest = state.get("room_chests", {}).get(room_key)
    if chest is not None:
        chest_notes: list[str] = []
        if chest.get("locked", False):
            chest_notes.append("locked")
        if chest.get("trapped", False):
            chest_notes.append("trapped")
        suffix = f" ({', '.join(chest_notes)})" if chest_notes else ""
        display_text(f"- Chest level {chest['level']}{suffix}.", config)
    else:
        display_text("- No chest.", config)

    door = state.get("room_doors", {}).get(room_key)
    if door is not None:
        display_text(f"- Door to following room: {'trapped' if door.get('trapped', False) else 'safe' }.", config)
    else:
        display_text("- No forward door beyond this room.", config)

    encounter = state.get("room_encounters", {}).get(room_key, {"has_monsters": False, "entries": []})
    if not encounter.get("has_monsters", False):
        display_text("- No monsters detected.", config)
        return

    entries = encounter.get("entries", [])
    display_text(f"- Monsters: {len(entries)}", config)
    for entry in entries:
        monster = entry.get("template", {})
        distance = entry.get("distance", "near")
        display_text(f"  • {monster.get('name', 'Unknown')} ({distance})", config)


def room_ground_bucket(state: dict) -> dict:
    key = str(state["room"])
    ground = state.setdefault("room_ground_items", {})
    if key not in ground:
        ground[key] = {"items": {}, "gear": []}
    return ground[key]


def drop_item_in_room(state: dict, *, item_id: str | None = None, gear: dict | None = None) -> None:
    bucket = room_ground_bucket(state)
    if item_id is not None:
        bucket["items"][item_id] = int(bucket["items"].get(item_id, 0)) + 1
    if gear is not None:
        bucket["gear"].append(gear)


def make_gear_item(state: dict | None, level: int, *, prefer_weapon: bool = False) -> dict:
    create_weapon = prefer_weapon or random.random() >= 0.5

    if not create_weapon:
        rating = random.randint(0, max(0, int(level)))
        template = random.choice(ARMOR_LIBRARY)
        return {
            "id": next_gear_id(state) if state is not None else -1,
            "kind": "armor",
            "name": f"{template['name']} +{rating}",
            "slot": template["slot"],
            "defense": template["defense"],
            "rating": rating,
        }

    template = random.choice(WEAPON_LIBRARY)
    base_min = 1 if int(template.get("hands_required", 1)) == 2 else 0
    rating = random.randint(base_min, max(base_min, int(level)))
    return {
        "id": next_gear_id(state) if state is not None else -1,
        "kind": "weapon",
        "name": f"{template['name']} +{rating}",
        "slot": "hand",
        "weapon_type": template["weapon_type"],
        "hands_required": int(template["hands_required"]),
        "can_hit_far": bool(template["can_hit_far"]),
        "damage_kind": template["damage_kind"],
        "rating": rating,
    }


def grant_gear(state: dict, level: int, config: EngineConfig) -> None:
    gear = make_gear_item(state, level)
    if not has_inventory_space_for_gear(state):
        display_text("No inventory space for gear.", config, style="error")
        return
    state.setdefault("gear_inventory", []).append(gear)
    display_text(f"Found gear: {gear['name']}", config)


def make_specific_weapon(state: dict, weapon_type: str, *, level: int = 1) -> dict:
    template = next(item for item in WEAPON_LIBRARY if item["weapon_type"] == weapon_type)
    base_min = 1 if int(template.get("hands_required", 1)) == 2 else 0
    rating = random.randint(base_min, max(base_min, int(level)))
    return {
        "id": next_gear_id(state),
        "kind": "weapon",
        "name": f"{template['name']} +{rating}",
        "slot": "hand",
        "weapon_type": template["weapon_type"],
        "hands_required": int(template["hands_required"]),
        "can_hit_far": bool(template["can_hit_far"]),
        "damage_kind": template["damage_kind"],
        "rating": rating,
    }


def make_specific_armor(state: dict, slot: str, defense: str | None = None, *, level: int = 1) -> dict:
    candidates = [item for item in ARMOR_LIBRARY if item["slot"] == slot]
    if defense is not None:
        candidates = [item for item in candidates if item["defense"] == defense]
    template = random.choice(candidates)
    rating = random.randint(0, max(0, int(level)))
    return {
        "id": next_gear_id(state),
        "kind": "armor",
        "name": f"{template['name']} +{rating}",
        "slot": template["slot"],
        "defense": template["defense"],
        "rating": rating,
    }


def equip_gear_direct(state: dict, gear: dict, preferred_slot: str | None = None) -> None:
    equipment = state.setdefault("equipment", {slot: None for slot in PLAYER_EQUIPMENT_SLOTS})
    gear_inventory = state.setdefault("gear_inventory", [])

    can_equip, reason = can_equip_gear(state, gear)
    if not can_equip:
        gear_inventory.append(gear)
        return

    if gear["kind"] == "weapon":
        hands_required = int(gear.get("hands_required", 1))
        if hands_required >= 2:
            replaced_left = equipment.get("l_hand")
            replaced_right = equipment.get("r_hand")
            equipment["l_hand"] = gear
            equipment["r_hand"] = gear
            if replaced_left and replaced_left.get("id") != gear.get("id"):
                gear_inventory.append(replaced_left)
            if replaced_right and replaced_right.get("id") not in {gear.get("id"), replaced_left.get("id") if replaced_left else None}:
                gear_inventory.append(replaced_right)
            return

        slot = preferred_slot or ("l_hand" if equipment.get("l_hand") is None else "r_hand")
        replaced = equipment.get(slot)
        equipment[slot] = gear
        if replaced and replaced.get("id") != gear.get("id"):
            gear_inventory.append(replaced)
        other_slot = "r_hand" if slot == "l_hand" else "l_hand"
        other = equipment.get(other_slot)
        if other and int(other.get("hands_required", 1)) >= 2:
            equipment[other_slot] = None
            if other.get("id") != gear.get("id"):
                gear_inventory.append(other)
        return

    slot = gear["slot"]
    replaced = equipment.get(slot)
    equipment[slot] = gear
    if replaced and replaced.get("id") != gear.get("id"):
        gear_inventory.append(replaced)


def ensure_known_spell(state: dict, spell_id: str) -> None:
    known = state.setdefault("known_spells", [])
    if spell_id not in known:
        known.append(spell_id)


def apply_character_class(state: dict, class_name: str, config: EngineConfig) -> None:
    state["class_name"] = class_name

    def adjust_stat(key: str, delta: int, minimum: int = 1) -> None:
        state[key] = max(minimum, int(state[key]) + delta)

    if class_name == "warrior":
        adjust_stat("max_health", 40)
        adjust_stat("max_energy", -40)
        adjust_stat("strength", 4)
        adjust_stat("intelligence", -4)

        if random.random() < 0.5:
            one_handed = [item["weapon_type"] for item in WEAPON_LIBRARY if int(item["hands_required"]) == 1]
            w1 = make_specific_weapon(state, random.choice(one_handed))
            w2 = make_specific_weapon(state, random.choice(one_handed))
            equip_gear_direct(state, w1, preferred_slot="l_hand")
            equip_gear_direct(state, w2, preferred_slot="r_hand")
        else:
            two_handed = [item["weapon_type"] for item in WEAPON_LIBRARY if int(item["hands_required"]) == 2]
            w2h = make_specific_weapon(state, random.choice(two_handed))
            equip_gear_direct(state, w2h)

        armor = make_specific_armor(state, "body", "ac")
        equip_gear_direct(state, armor)

    elif class_name == "thief":
        adjust_stat("dexterity", 4)
        adjust_stat("strength", -2)
        adjust_stat("intelligence", -2)
        one_handed = [item["weapon_type"] for item in WEAPON_LIBRARY if int(item["hands_required"]) == 1]
        weapon = make_specific_weapon(state, random.choice(one_handed))
        cloak = make_specific_armor(state, "cloak", "evasion")
        equip_gear_direct(state, weapon)
        equip_gear_direct(state, cloak)

    elif class_name == "mage":
        adjust_stat("max_energy", 40)
        adjust_stat("max_health", -40)
        adjust_stat("intelligence", 4)
        adjust_stat("strength", -4)
        spell_weapon = make_specific_weapon(state, random.choice(["wand", "quarterstaff"]))
        robe = make_specific_armor(state, "body", "mr")
        equip_gear_direct(state, spell_weapon)
        equip_gear_direct(state, robe)
        ensure_known_spell(state, "magic_missile")

    elif class_name == "cleric":
        adjust_stat("intelligence", 2)
        adjust_stat("strength", 2)
        adjust_stat("dexterity", -2)
        adjust_stat("perception", -2)
        mace = make_specific_weapon(state, "mace")
        robe = make_specific_armor(state, "body", "mr")
        equip_gear_direct(state, mace)
        equip_gear_direct(state, robe)
        ensure_known_spell(state, "heal")

    elif class_name == "ranger":
        adjust_stat("dexterity", 2)
        adjust_stat("perception", 2)
        adjust_stat("intelligence", -2)
        adjust_stat("strength", -2)
        bow = make_specific_weapon(state, "bow")
        hand_item = make_specific_weapon(state, random.choice(["dagger", "sling", "shield"]))
        feet_item = make_specific_armor(state, "feet")
        equip_gear_direct(state, bow)
        state.setdefault("gear_inventory", []).append(hand_item)
        equip_gear_direct(state, feet_item)
        ensure_known_spell(state, "summon_animal")

    state["health"] = int(state["max_health"])
    state["energy"] = int(state["max_energy"])
    display_text(f"Class selected: {class_name.title()}", config, style="title")


def apply_character_race(state: dict, race_name: str, config: EngineConfig) -> None:
    state["race_name"] = race_name
    if race_name == "elf":
        state["evasion"] = int(state.get("evasion", 0)) + 10
    elif race_name == "undead":
        state["hunger"] = 0
    display_text(f"Race selected: {race_name.title()}", config, style="title")


def on_enter_new_room(state: dict, config: EngineConfig) -> None:
    if state.get("race_name") == "undead":
        return

    hunger_before = int(state.get("hunger", 0))
    if hunger_before == 0:
        damage = random.randint(HUNGER_STARVE_DAMAGE_MIN, HUNGER_STARVE_DAMAGE_MAX)
        state["health"] = max(0, int(state["health"]) - damage)
        display_text(f"Starvation hurts you for {damage} damage.", config, style="error")

    tick = random.randint(HUNGER_ROOM_TICK_MIN, HUNGER_ROOM_TICK_MAX)
    max_hunger = max(0, int(state.get("max_hunger", MAX_HUNGER)))
    state["hunger"] = min(max_hunger, hunger_before + tick)
    display_text(f"Hunger increases by {tick} ({state['hunger']}/{max_hunger}).", config)


def make_room_chest(state: dict) -> dict | None:
    if random.random() > CHEST_SPAWN_CHANCE:
        return None
    level = random.randint(1, max(1, int(state["floor"])))
    return {
        "level": level,
        "locked": random.random() < CHEST_LOCK_CHANCE,
        "trapped": random.random() < CHEST_TRAP_CHANCE,
        "trap_known": False,
        "opened": False,
    }


def make_room_door(state: dict) -> dict | None:
    if int(state.get("room", 1)) >= int(state.get("rooms_in_floor", 1)):
        return None
    if random.random() > DOOR_SPAWN_CHANCE:
        return None
    return {
        "trapped": random.random() < DOOR_TRAP_CHANCE,
        "trap_known": False,
        "opened": False,
    }


def current_chest(state: dict) -> dict | None:
    key = str(state["room"])
    room_chests = state.setdefault("room_chests", {})
    chest = room_chests.get(key)
    if not chest:
        return None
    if chest.get("opened", False):
        return None
    return chest


def current_door(state: dict) -> dict | None:
    key = str(state["room"])
    room_doors = state.setdefault("room_doors", {})
    door = room_doors.get(key)
    if not door:
        return None
    if door.get("opened", False):
        return None
    return door


def maybe_learn_spell_from_item(state: dict, item_id: str, config: EngineConfig) -> bool:
    spell_id = SPELLBOOK_SPELL_MAP.get(item_id)
    if not spell_id:
        return False

    spell_name = SPELL_LIBRARY[spell_id]["name"]
    known = state.setdefault("known_spells", [])
    if spell_id in known:
        display_text(f"You find {ITEM_LIBRARY[item_id]['name']}, but already know {spell_name}.", config)
        return True

    known.append(spell_id)
    display_text(f"You study {ITEM_LIBRARY[item_id]['name']} and learn {spell_name}!", config, style="title")
    return True


def grant_item(state: dict, item_id: str, config: EngineConfig) -> None:
    if maybe_learn_spell_from_item(state, item_id, config):
        return
    if not has_inventory_space_for_item(state, item_id):
        display_text("No inventory space for item.", config, style="error")
        return
    state["inventory"][item_id] = state["inventory"].get(item_id, 0) + 1
    drop_name = ITEM_LIBRARY.get(item_id, {}).get("name", item_id)
    display_text(f"Found item: {drop_name}", config)


def spawn_room_encounter(state: dict, config: EngineConfig) -> None:
    room_number = int(state["room"])
    room_key = str(room_number)
    ensure_room_generated(state, room_number)

    shop = current_shop(state)
    if shop is not None:
        state["current_enemies"] = []
        if room_number not in set(state.get("cleared_rooms", [])):
            state.setdefault("cleared_rooms", []).append(room_number)
        display_text("You find a traveling shop in this room.", config, style="title")
        door = current_door(state)
        if door:
            display_text("A closed door leads deeper.", config)
        return

    if room_number in set(state.get("cleared_rooms", [])):
        state["current_enemies"] = []
        chest = current_chest(state)
        door = current_door(state)
        if chest:
            display_text(f"A level {chest['level']} chest rests here.", config)
        if door:
            display_text("A closed door leads deeper.", config)
        return

    if random.random() > ROOM_MONSTER_CHANCE:
        state["current_enemies"] = []
        state.setdefault("cleared_rooms", []).append(room_number)
        display_text("The room is quiet. No monsters appear.", config)
        chest = current_chest(state)
        door = current_door(state)
        if chest:
            display_text(f"A level {chest['level']} chest rests here.", config)
        if door:
            display_text("A closed door leads deeper.", config)
        return

    encounter = state.setdefault("room_encounters", {}).get(room_key, {"has_monsters": False, "entries": []})
    if not encounter.get("has_monsters", False):
        state["current_enemies"] = []
        state.setdefault("cleared_rooms", []).append(room_number)
        display_text("The room is quiet. No monsters appear.", config)
        chest = current_chest(state)
        door = current_door(state)
        if chest:
            display_text(f"A level {chest['level']} chest rests here.", config)
        if door:
            display_text("A closed door leads deeper.", config)
        return

    enemies = [
        make_enemy(entry["template"], int(state["floor"]), distance_override=entry.get("distance"))
        for entry in encounter.get("entries", [])
    ]
    state["current_enemies"] = enemies
    display_text(f"Ambush! {len(enemies)} monster(s) enter the room.", config, style="error")
    chest = current_chest(state)
    door = current_door(state)
    if chest:
        display_text(f"You also spot a level {chest['level']} chest.", config)
    if door:
        display_text("A closed door blocks the next passage.", config)


def choose_enemy_index(
    state: dict,
    config: EngineConfig,
    *,
    allow_cancel: bool = True,
    allowed_indices: set[int] | None = None,
) -> int | None:
    indexed = [
        (index, enemy)
        for index, enemy in enumerate(state.get("current_enemies", []))
        if enemy["health"] > 0 and (allowed_indices is None or index in allowed_indices)
    ]
    if not indexed:
        return None

    options = []
    for _, enemy in indexed:
        awareness = "aware" if enemy.get("aware", False) else "unaware"
        distance = enemy.get("distance", "near")
        options.append(f"{enemy['name']} ({enemy['health']}/{enemy['max_health']} HP | {distance} | {awareness})")
    if allow_cancel:
        options.append("Back")
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    if selected == "Back":
        return None
    selected_position = options.index(selected)
    return indexed[selected_position][0]


def award_loot_and_exp(state: dict, enemy: dict, config: EngineConfig) -> None:
    exp_gain = int(enemy.get("exp", 0)) * exp_multiplier_for_race(state)
    state["exp"] += exp_gain
    display_text(f"Defeated {enemy['name']} (+{exp_gain} EXP).", config)

    if random.random() < MONSTER_GOLD_DROP_CHANCE:
        gold_gain = random.randint(0, max(0, int(enemy.get("max_gold", 0))))
        state["gold"] += gold_gain
        if gold_gain > 0:
            display_text(f"Looted {gold_gain} gold.", config)

    if enemy.get("item_drops") and random.random() < MONSTER_ITEM_DROP_CHANCE:
        drop = random.choice(enemy["item_drops"])
        grant_item(state, drop, config)

    enemy_weapon = enemy.get("weapon")
    if enemy_weapon:
        weapon_drop = dict(enemy_weapon)
        weapon_drop["id"] = next_gear_id(state)
        if has_inventory_space_for_gear(state):
            state.setdefault("gear_inventory", []).append(weapon_drop)
            display_text(f"Recovered weapon: {weapon_drop['name']}", config)
        else:
            display_text("No inventory space for recovered weapon.", config, style="error")

    if random.random() < MONSTER_GEAR_DROP_CHANCE:
        grant_gear(state, int(state.get("floor", 1)), config)


def handle_level_ups(state: dict, config: EngineConfig) -> None:
    while state["exp"] >= state["next_level_cost"]:
        state["exp"] -= state["next_level_cost"]
        state["level"] += 1
        state["level_ups_done"] += 1

        display_text("Level Up!", config, style="title")
        display_text(f"You reached level {state['level']}", config)

        options = [
            "+1 Strength",
            "+1 Dexterity",
            "+1 Intelligence",
            "+1 Perception",
            "+10 Max Health",
            "+10 Max Energy",
        ]
        mapping = render_menu(options, config)
        selected = options[mapping[prompt_choice(mapping.keys(), config)]]

        if selected == "+1 Strength":
            state["strength"] += LEVEL_UP_STAT_GAIN
        elif selected == "+1 Dexterity":
            state["dexterity"] += LEVEL_UP_STAT_GAIN
        elif selected == "+1 Intelligence":
            state["intelligence"] += LEVEL_UP_STAT_GAIN
        elif selected == "+1 Perception":
            state["perception"] += LEVEL_UP_STAT_GAIN
        elif selected == "+10 Max Health":
            state["max_health"] += LEVEL_UP_VITAL_GAIN
            state["health"] = min(state["max_health"], state["health"] + LEVEL_UP_VITAL_GAIN)
        elif selected == "+10 Max Energy":
            state["max_energy"] += LEVEL_UP_VITAL_GAIN
            state["energy"] = min(state["max_energy"], state["energy"] + LEVEL_UP_VITAL_GAIN)

        state["next_level_cost"] = level_cost_for_level_up(int(state["level_ups_done"]))


def remove_dead_enemies(state: dict, config: EngineConfig) -> None:
    alive = []
    for enemy in state.get("current_enemies", []):
        if enemy["health"] <= 0:
            award_loot_and_exp(state, enemy, config)
        else:
            alive.append(enemy)
    state["current_enemies"] = alive

    if not alive:
        room_number = int(state["room"])
        if room_number not in set(state.get("cleared_rooms", [])):
            state.setdefault("cleared_rooms", []).append(room_number)
            state["rooms_cleared"] += 1
        handle_level_ups(state, config)
        display_text("Room cleared.", config)


def player_attack(state: dict, config: EngineConfig) -> bool:
    if not state.get("current_enemies"):
        display_text("No enemies in this room.", config, style="error")
        return False

    weapons = equipped_player_weapons(state)
    if not weapons:
        weapons = [
            {
                "id": -1,
                "name": "Unarmed",
                "weapon_type": "unarmed",
                "hands_required": 1,
                "can_hit_far": False,
                "damage_kind": "physical",
                "rating": 0,
            }
        ]

    for weapon in weapons:
        alive_targets = {
            index
            for index, enemy in enumerate(state.get("current_enemies", []))
            if enemy.get("health", 0) > 0 and weapon_can_hit_target(weapon, enemy)
        }
        if not alive_targets:
            display_text(f"{weapon['name']} cannot reach any target.", config, style="error")
            continue

        target_index = choose_enemy_index(state, config, allow_cancel=True, allowed_indices=alive_targets)
        if target_index is None:
            continue

        target = state["current_enemies"][target_index]
        player_roll = roll_stat(attack_stat_for_weapon(state, weapon))
        enemy_roll = roll_stat(target["dexterity"])
        if player_roll <= enemy_roll:
            display_text(f"You miss {target['name']} with {weapon['name']}.", config, style="error")
            continue

        potential = int(state["strength"]) + int(weapon.get("rating", 0))
        multiplier = weapon_damage_multiplier(weapon, target)
        if weapon_damage_kind(weapon) == "physical":
            multiplier *= orc_physical_damage_multiplier(state)
        final_potential = max(1, int(round(float(potential) * float(multiplier))))
        raw_damage = random.randint(1, final_potential)
        damage_kind = weapon_damage_kind(weapon)
        dealt, blocked = apply_mitigated_damage(
            target,
            raw_damage,
            damage_kind,
            ignore_armor=weapon_ignores_armor(weapon),
        )
        display_text(
            f"{weapon['name']} hits {target['name']} for {dealt} {damage_kind} (blocked {blocked}).",
            config,
        )
        try_blind_enemy_counterattack(state, config, target, weapon)

        if target["health"] <= 0 and weapon_cleave_enabled(weapon):
            cleave_targets = [
                enemy
                for enemy in state.get("current_enemies", [])
                if enemy.get("health", 0) > 0 and enemy is not target and weapon_can_hit_target(weapon, enemy)
            ]
            if cleave_targets:
                cleave_target = cleave_targets[0]
                cleave_raw = random.randint(1, final_potential)
                cleave_dealt, cleave_blocked = apply_mitigated_damage(
                    cleave_target,
                    cleave_raw,
                    damage_kind,
                    ignore_armor=weapon_ignores_armor(weapon),
                )
                display_text(
                    f"{weapon['name']} cleaves into {cleave_target['name']} for {cleave_dealt} (blocked {cleave_blocked}).",
                    config,
                )

    remove_dead_enemies(state, config)
    return True


def cast_heal(caster: dict, config: EngineConfig, *, label: str) -> bool:
    heal_amount = random.randint(SPELL_HEAL_MIN, SPELL_HEAL_MAX)
    pre = caster["health"]
    caster["health"] = min(caster["max_health"], caster["health"] + heal_amount)
    actual = caster["health"] - pre
    display_text(f"{label} restores {actual} HP.", config)
    return True


def cast_magic_missile(target: dict, config: EngineConfig, *, label: str, target_label: str) -> bool:
    damage = random.randint(SPELL_MAGIC_MISSILE_MIN, SPELL_MAGIC_MISSILE_MAX)
    dealt, blocked = apply_mitigated_damage(target, damage, "magic")
    display_text(f"{label} hits {target_label} for {dealt} magic damage (blocked {blocked}).", config)
    return True


def cast_fireball(target_index: int, targets: list[dict], config: EngineConfig, *, label: str) -> bool:
    main_target = targets[target_index]
    main_damage = random.randint(SPELL_FIREBALL_MAIN_MIN, SPELL_FIREBALL_MAIN_MAX)
    dealt_main, blocked_main = apply_mitigated_damage(main_target, main_damage, "magic")
    display_text(f"{label} scorches {main_target['name']} for {dealt_main} magic (blocked {blocked_main}).", config)

    for index, enemy in enumerate(targets):
        if index == target_index or enemy["health"] <= 0:
            continue
        splash = random.randint(SPELL_FIREBALL_SPLASH_MIN, SPELL_FIREBALL_SPLASH_MAX)
        dealt_splash, blocked_splash = apply_mitigated_damage(enemy, splash, "magic")
        display_text(f"Splash hits {enemy['name']} for {dealt_splash} magic (blocked {blocked_splash}).", config)
    return True


def advance_on_enemy(state: dict, config: EngineConfig) -> bool:
    if not alive_enemies(state):
        display_text("No enemies to advance on.", config, style="error")
        return False

    target_index = choose_enemy_index(state, config, allow_cancel=True)
    if target_index is None:
        return False

    target = state["current_enemies"][target_index]
    if target.get("distance", "near") == "near":
        display_text(f"You are already near {target['name']}.", config)
        return False

    target["distance"] = "near"
    display_text(f"You advance on {target['name']} and close the gap.", config)
    return True


def gear_slot_label(gear: dict | None) -> str:
    if not gear:
        return "(empty)"
    return gear["name"]


def show_equipment_menu(state: dict, config: EngineConfig) -> bool:
    gear_inventory = state.setdefault("gear_inventory", [])
    if not gear_inventory:
        display_text("No unequipped gear.", config)
        return False

    options = [gear["name"] for gear in gear_inventory]
    options.append("Back")
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    if selected == "Back":
        return False

    gear_index = options.index(selected)
    gear = gear_inventory[gear_index]
    equipment = state.setdefault("equipment", {slot: None for slot in PLAYER_EQUIPMENT_SLOTS})

    can_equip, reason = can_equip_gear(state, gear)
    if not can_equip:
        display_text(reason or "Cannot equip that item.", config, style="error")
        return False

    if gear["kind"] == "weapon":
        hands_required = int(gear.get("hands_required", 1))

        if hands_required >= 2:
            replaced_left = equipment.get("l_hand")
            replaced_right = equipment.get("r_hand")
            equipment["l_hand"] = gear
            equipment["r_hand"] = gear
            gear_inventory.pop(gear_index)
            if replaced_left and replaced_left.get("id") != gear.get("id"):
                gear_inventory.append(replaced_left)
            if replaced_right and replaced_right.get("id") not in {gear.get("id"), replaced_left.get("id") if replaced_left else None}:
                gear_inventory.append(replaced_right)
            display_text(f"Equipped {gear['name']} with both hands.", config)
            return False

        hand_options = [
            f"Left Hand ({gear_slot_label(equipment.get('l_hand'))})",
            f"Right Hand ({gear_slot_label(equipment.get('r_hand'))})",
            "Back",
        ]
        hand_map = render_menu(hand_options, config)
        hand_choice = hand_options[hand_map[prompt_choice(hand_map.keys(), config)]]
        if hand_choice == "Back":
            return False
        slot = "l_hand" if hand_choice.startswith("Left") else "r_hand"

        occupying = equipment.get(slot)
        other_slot = "r_hand" if slot == "l_hand" else "l_hand"
        other_occupying = equipment.get(other_slot)
        if other_occupying and other_occupying.get("kind") == "weapon" and int(other_occupying.get("hands_required", 1)) >= 2:
            equipment[other_slot] = None
            if not occupying or occupying.get("id") != other_occupying.get("id"):
                gear_inventory.append(other_occupying)
    else:
        slot = gear["slot"]

    replaced = equipment.get(slot)
    equipment[slot] = gear
    gear_inventory.pop(gear_index)
    if replaced:
        gear_inventory.append(replaced)
    display_text(f"Equipped {gear['name']} to {slot}.", config)
    return False


def show_drop_menu(state: dict, config: EngineConfig) -> bool:
    options: list[str] = []
    actions: list[tuple[str, object]] = []

    for item_id, count in state.get("inventory", {}).items():
        if int(count) <= 0:
            continue
        options.append(f"Drop {ITEM_LIBRARY.get(item_id, {}).get('name', item_id)} x{count}")
        actions.append(("item", item_id))

    for gear in state.get("gear_inventory", []):
        options.append(f"Drop {gear['name']}")
        actions.append(("gear", int(gear.get("id", -1))))

    if not options:
        display_text("No carried items to drop.", config)
        return False

    options.append("Back")
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    if selected == "Back":
        return False

    action_kind, action_value = actions[options.index(selected)]
    if action_kind == "item":
        item_id = str(action_value)
        state["inventory"][item_id] = max(0, int(state["inventory"].get(item_id, 0)) - 1)
        drop_item_in_room(state, item_id=item_id)
        display_text(f"Dropped {ITEM_LIBRARY.get(item_id, {}).get('name', item_id)}.", config)
        return False

    gear_id = int(action_value)
    gear_inventory = state.get("gear_inventory", [])
    for index, gear in enumerate(list(gear_inventory)):
        if int(gear.get("id", -1)) != gear_id:
            continue
        dropped = gear_inventory.pop(index)
        drop_item_in_room(state, gear=dropped)
        display_text(f"Dropped {dropped['name']}.", config)
        return False

    return False


def run_shop(state: dict, config: EngineConfig) -> bool:
    shop = current_shop(state)
    if not shop:
        display_text("No shop in this room.", config, style="error")
        return False

    offers = list(shop.get("offers", []))
    if not offers:
        display_text("The shop is sold out.", config)
        return False

    display_text("Shop", config, style="title")
    display_text(f"Gold: {state['gold']} | Inventory: {inventory_slots_used(state)}/{INVENTORY_SLOT_LIMIT}", config)

    options: list[str] = []
    for offer in offers:
        if offer["kind"] == "item":
            item_id = offer["item_id"]
            options.append(f"{ITEM_LIBRARY[item_id]['name']} - {offer['price']}g")
        else:
            options.append(f"{offer['gear']['name']} - {offer['price']}g")
    options.append("Back")

    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    if selected == "Back":
        return False

    selected_index = options.index(selected)
    offer = offers[selected_index]
    price = int(offer["price"])
    if int(state["gold"]) < price:
        display_text("Not enough gold.", config, style="error")
        return False

    if offer["kind"] == "item":
        item_id = offer["item_id"]
        if not has_inventory_space_for_item(state, item_id):
            display_text("No inventory space for that item.", config, style="error")
            return False
        state["gold"] -= price
        grant_item(state, item_id, config)
        return False

    if not has_inventory_space_for_gear(state):
        display_text("No inventory space for that gear.", config, style="error")
        return False
    purchased = dict(offer["gear"])
    purchased["id"] = next_gear_id(state)
    state["gold"] -= price
    state.setdefault("gear_inventory", []).append(purchased)
    display_text(f"Purchased {purchased['name']}.", config)
    return False


def cast_player_spell(state: dict, config: EngineConfig) -> bool:
    spells = list(state.get("known_spells", []))
    if not spells:
        display_text("You do not know any spells.", config, style="error")
        return False

    options = [f"{SPELL_LIBRARY[spell]['name']} ({SPELL_LIBRARY[spell]['cost']} EN)" for spell in spells]
    options.append("Back")
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    if selected == "Back":
        return False

    spell_index = options.index(selected)
    spell_id = spells[spell_index]
    cost = int(SPELL_LIBRARY[spell_id]["cost"])
    if state["energy"] < cost:
        display_text("Not enough energy.", config, style="error")
        return False

    if spell_id in {"magic_missile", "fireball"} and not state.get("current_enemies"):
        display_text("No target available.", config, style="error")
        return False

    state["energy"] -= cost

    if spell_id == "heal":
        cast_heal(state, config, label="Heal")
    elif spell_id == "magic_missile":
        target_index = choose_enemy_index(state, config, allow_cancel=True)
        if target_index is None:
            state["energy"] += cost
            return False
        target = state["current_enemies"][target_index]
        cast_magic_missile(target, config, label="Magic Missile", target_label=target["name"])
    elif spell_id == "fireball":
        target_index = choose_enemy_index(state, config, allow_cancel=True)
        if target_index is None:
            state["energy"] += cost
            return False
        cast_fireball(target_index, state["current_enemies"], config, label="Fireball")
    elif spell_id == "teleport":
        if random.random() < SPELL_TELEPORT_BACK_CHANCE:
            destination = max(1, int(state["room"]) - 1)
            direction = "back"
        else:
            destination = min(int(state["rooms_in_floor"]), int(state["room"]) + 1)
            direction = "forward"
        state["room"] = destination
        state["current_enemies"] = []
        if state.get("active_summon"):
            display_text("Your summoned companion fades away between rooms.", config)
        state["active_summon"] = None
        if direction == "back":
            state.setdefault("cleared_rooms", []).append(destination)
        display_text(f"Teleport shifts you {direction} to room {destination}.", config)
        on_enter_new_room(state, config)
        spawn_room_encounter(state, config)
        return True
    elif spell_id == "summon_animal":
        if state.get("active_summon"):
            display_text("You already have a summoned ally.", config, style="error")
            state["energy"] += cost
            return False
        state["active_summon"] = {
            "name": "Wolf",
            "health": SUMMON_WOLF_HEALTH,
            "max_health": SUMMON_WOLF_HEALTH,
            "strength": SUMMON_WOLF_STRENGTH,
            "dexterity": SUMMON_WOLF_DEXTERITY,
            "perception": SUMMON_WOLF_PERCEPTION,
            "intelligence": SUMMON_WOLF_INTELLIGENCE,
        }
        display_text("You summon a wolf to fight at your side.", config, style="title")
        return True
    elif spell_id == "clairvoyance":
        describe_room_clairvoyance(state, config)
        return True
    elif spell_id == "blink":
        enemies = alive_enemies(state)
        if not enemies:
            display_text("Blink has no effect with no enemies present.", config)
            return True
        for enemy in enemies:
            enemy["distance"] = "near" if random.random() < 0.5 else "far"
        display_text("Reality shimmers. Enemy positions scramble.", config)
        return True

    remove_dead_enemies(state, config)
    return True


def run_summon_phase(state: dict, config: EngineConfig) -> None:
    summon = state.get("active_summon")
    if not summon:
        return
    if summon.get("health", 0) <= 0:
        state["active_summon"] = None
        return

    enemies = alive_enemies(state)
    if not enemies:
        return

    target = enemies[0]
    if target.get("distance", "near") == "far":
        target["distance"] = "near"
        display_text("Wolf dashes in and closes distance.", config)
        return

    wolf_roll = roll_stat(summon["dexterity"])
    target_roll = roll_stat(target["dexterity"])
    if wolf_roll <= target_roll:
        display_text("Wolf misses.", config)
        return

    raw_damage = roll_stat(summon["strength"])
    dealt, blocked = apply_mitigated_damage(target, raw_damage, "physical")
    display_text(f"Wolf bites {target['name']} for {dealt} (blocked {blocked}).", config)
    remove_dead_enemies(state, config)


def enemy_take_turn(state: dict, config: EngineConfig, enemy: dict) -> None:
    if enemy["health"] <= 0:
        return

    if not enemy.get("aware", False):
        perception_roll = roll_stat(enemy.get("perception", 1))
        player_stealth_roll = roll_stat(state["dexterity"])
        if perception_roll > player_stealth_roll:
            enemy["aware"] = True
            display_text(f"{enemy['name']} notices you!", config, style="error")
        else:
            display_text(f"{enemy['name']} remains unaware.", config)
            return

    enemy_tags = set(enemy.get("tags", []))

    if (
        enemy.get("distance", "near") == "far"
        and enemy.get("ai", "melee") == "melee"
        and "immobile" not in enemy_tags
    ):
        enemy["distance"] = "near"
        display_text(f"{enemy['name']} rushes toward you.", config, style="error")
        return

    actions = ["attack"] + list(enemy.get("spells", []))
    selected_action = random.choice(actions)

    if "vocal" in enemy_tags and random.random() < 0.5:
        alert_other_enemies(state, enemy, config)

    if selected_action != "attack":
        spell_cost = int(SPELL_LIBRARY[selected_action]["cost"])
        if enemy["energy"] >= spell_cost:
            enemy["energy"] -= spell_cost
            if selected_action == "heal":
                cast_heal(enemy, config, label=f"{enemy['name']} casts Heal")
                return
            if selected_action == "magic_missile":
                cast_magic_missile(
                    state,
                    config,
                    label=f"{enemy['name']} casts Magic Missile",
                    target_label="you",
                )
                return
            if selected_action == "fireball":
                main = random.randint(SPELL_FIREBALL_MAIN_MIN, SPELL_FIREBALL_MAIN_MAX)
                dealt, blocked = apply_mitigated_damage(state, main, "magic")
                display_text(
                    f"{enemy['name']} casts Fireball for {dealt} magic damage (blocked {blocked}).",
                    config,
                    style="error",
                )
                return
            if selected_action == "teleport":
                display_text(f"{enemy['name']} casts Teleport and repositions.", config)
                return

    weapon = enemy.get("weapon")
    distance_far = enemy.get("distance", "near") == "far"

    if "blind" in enemy_tags:
        display_text(f"{enemy['name']} is blind and cannot open with a physical attack.", config)
        return

    if weapon:
        weapon_type = weapon.get("weapon_type")
        can_hit_far = bool(weapon.get("can_hit_far", False))
        if distance_far and not can_hit_far:
            display_text(f"{enemy['name']} cannot reach you with {weapon['name']}.", config)
            return

        enemy_roll = roll_stat(attack_stat_for_weapon(enemy, weapon))
        player_roll = roll_stat(state["dexterity"])
        if enemy_roll <= player_roll:
            display_text(f"{enemy['name']} misses with {weapon['name']}.", config)
            return

        potential = int(enemy["strength"]) + int(weapon.get("rating", 0))
        if weapon_type == "sword":
            mult = 1.5
        elif weapon_type == "shield":
            mult = 0.25
        elif weapon_type == "claymore":
            mult = 3.0
        elif weapon_type == "greataxe":
            mult = 2.0
        elif weapon_type in {"bow", "quarterstaff"} and distance_far:
            mult = 2.0
        else:
            mult = 1.0

        final_potential = max(1, int(round(float(potential) * float(mult))))
        raw_damage = random.randint(1, final_potential)
        damage_kind = weapon.get("damage_kind", "physical")
        dealt, blocked = apply_mitigated_damage(
            state,
            raw_damage,
            damage_kind,
            ignore_armor=(weapon_type == "mace"),
        )
        display_text(
            f"{enemy['name']} hits you with {weapon['name']} for {dealt} {damage_kind} (blocked {blocked}).",
            config,
            style="error",
        )
        return

    enemy_roll = roll_stat(enemy["dexterity"])
    player_roll = roll_stat(state["dexterity"])
    if enemy_roll <= player_roll:
        display_text(f"{enemy['name']} misses.", config)
        return

    if distance_far and enemy.get("ai", "melee") == "melee":
        display_text(f"{enemy['name']} is too far to strike this turn.", config)
        return
    damage = roll_stat(enemy["strength"])
    dealt, blocked = apply_mitigated_damage(state, damage, "physical")
    display_text(f"{enemy['name']} hits you for {dealt} damage (blocked {blocked}).", config, style="error")


def run_enemy_phase(state: dict, config: EngineConfig) -> None:
    if not state.get("current_enemies"):
        return
    for enemy in list(state["current_enemies"]):
        if state["health"] <= 0:
            return
        enemy_take_turn(state, config, enemy)


def use_item(state: dict, config: EngineConfig, *, in_battle: bool) -> bool:
    inventory = state.get("inventory", {})
    available = [item for item, count in inventory.items() if count > 0]
    if not available:
        display_text("Inventory is empty.", config, style="error")
        return False

    options = [f"{ITEM_LIBRARY[item]['name']} x{inventory[item]}" for item in available]
    options.append("Back")
    mapping = render_menu(options, config)
    selected = options[mapping[prompt_choice(mapping.keys(), config)]]
    if selected == "Back":
        return False

    item_id = available[options.index(selected)]
    item_meta = ITEM_LIBRARY[item_id]
    if in_battle and not item_meta["battle_ok"]:
        display_text("That item cannot be used in battle.", config, style="error")
        return False
    if (not in_battle) and not item_meta["outside_ok"]:
        display_text("That item cannot be used here.", config, style="error")
        return False

    inventory[item_id] -= 1
    if item_id == "hp_potion":
        restore = random.randint(HP_POTION_MIN, HP_POTION_MAX)
        state["health"] = min(state["max_health"], state["health"] + restore)
        display_text(f"You recover {restore} HP.", config)
    elif item_id == "energy_potion":
        restore = random.randint(ENERGY_POTION_MIN, ENERGY_POTION_MAX)
        state["energy"] = min(state["max_energy"], state["energy"] + restore)
        display_text(f"You recover {restore} energy.", config)
    elif item_id == "ration":
        if state.get("race_name") == "undead":
            inventory[item_id] += 1
            display_text("Undead cannot eat rations.", config, style="error")
            return False
        state["hunger"] = 0
        display_text("You eat a ration and reset hunger to 0.", config)
    elif item_id == "bedroll":
        state["day"] += BEDROLL_DAY_COST
        state["health"] = state["max_health"]
        state["energy"] = state["max_energy"]
        display_text("Bedroll used. Fully rested (+1 day).", config)
    return True


def try_monster_move_block(state: dict, config: EngineConfig) -> bool:
    for enemy in alive_enemies(state):
        enemy_tags = set(enemy.get("tags", []))
        if "immobile" in enemy_tags or "intangible" in enemy_tags:
            continue
        if not enemy.get("aware", False):
            continue
        if random.random() < MONSTER_MOVE_BLOCK_CHANCE:
            display_text(f"{enemy['name']} blocks your path!", config, style="error")
            return True
    return False


def try_open_chest(state: dict, config: EngineConfig) -> bool:
    chest = current_chest(state)
    if not chest:
        display_text("No unopened chest in this room.", config, style="error")
        return False

    chest_level = int(chest["level"])

    if chest.get("locked", False):
        if skill_check(state["dexterity"], chest_level):
            chest["locked"] = False
            display_text("You pick the lock.", config)
        else:
            display_text("Lockpicking fails.", config, style="error")
        return True

    if chest.get("trapped", False):
        if not chest.get("trap_known", False) and skill_check(state["perception"], chest_level):
            chest["trap_known"] = True
            display_text("You spot a trap before opening the chest.", config)

        if chest.get("trap_known", False):
            if skill_check(state["dexterity"], chest_level):
                chest["trapped"] = False
                chest["trap_known"] = False
                display_text("You disarm the trap.", config)
            else:
                display_text("You fail to disarm the trap.", config, style="error")
            return True

        if skill_check(state["perception"], chest_level):
            chest["trap_known"] = True
            display_text("You notice the trap at the last moment.", config)
            return True

        display_text("Trap triggered!", config, style="error")
        if skill_check(state["dexterity"], chest_level):
            display_text("You evade the trap.", config)
        elif trap_evaded(state):
            display_text("You avoid the trap with pure evasion.", config)
        else:
            trap_damage = random.randint(CHEST_TRAP_DAMAGE_MIN, chest_level)
            state["health"] = max(0, state["health"] - trap_damage)
            display_text(f"The trap hits you for {trap_damage} damage.", config, style="error")
        chest["trapped"] = False
        chest["trap_known"] = False
        return True

    item_count = random.randint(CHEST_ITEMS_MIN, CHEST_ITEMS_MAX)
    for _ in range(item_count):
        if random.random() < CHEST_GEAR_CHANCE:
            grant_gear(state, chest_level, config)
        else:
            grant_item(state, random.choice(CHEST_ITEM_POOL), config)

    gold_min = CHEST_GOLD_MIN
    gold_max = max(gold_min, chest_level * CHEST_GOLD_PER_LEVEL_MAX)
    gold_gain = random.randint(gold_min, gold_max)
    state["gold"] += gold_gain
    display_text(f"You loot {gold_gain} gold from the chest.", config)

    chest["opened"] = True
    chest["locked"] = False
    chest["trapped"] = False
    chest["trap_known"] = False
    return True


def try_open_door(state: dict, config: EngineConfig) -> bool:
    door = current_door(state)
    if not door:
        display_text("No closed door in this room.", config, style="error")
        return False

    door_level = max(1, int(state.get("floor", 1)))

    if door.get("trapped", False):
        if not door.get("trap_known", False) and skill_check(state["perception"], door_level):
            door["trap_known"] = True
            display_text("You detect a trap on the door.", config)

        if door.get("trap_known", False):
            if skill_check(state["dexterity"], door_level):
                door["trapped"] = False
                door["trap_known"] = False
                display_text("You disarm the door trap.", config)
            else:
                display_text("You fail to disarm the door trap.", config, style="error")
            return True

        if skill_check(state["perception"], door_level):
            door["trap_known"] = True
            display_text("You notice the trap at the last second.", config)
            return True

        display_text("Door trap triggered!", config, style="error")
        if skill_check(state["dexterity"], door_level):
            display_text("You dodge the trap.", config)
        elif trap_evaded(state):
            display_text("You avoid the trap with pure evasion.", config)
        else:
            trap_damage = random.randint(CHEST_TRAP_DAMAGE_MIN, door_level)
            state["health"] = max(0, state["health"] - trap_damage)
            display_text(f"You take {trap_damage} trap damage.", config, style="error")
        door["trapped"] = False
        door["trap_known"] = False
        return True

    door["opened"] = True
    display_text("You spend a turn opening the door.", config)
    return True


def move_between_rooms(state: dict, config: EngineConfig, *, retreat: bool) -> bool:
    room = int(state["room"])
    last_room = int(state["rooms_in_floor"])
    enemies_present = bool(alive_enemies(state))

    if retreat and room <= 1:
        display_text("You cannot retreat from the first room of a floor.", config, style="error")
        return False

    if (not retreat) and room >= last_room and enemies_present:
        display_text("You must clear this final room before descending.", config, style="error")
        return False

    if (not retreat) and room < last_room:
        door = current_door(state)
        if door and not door.get("opened", False):
            display_text("A closed door blocks the way. Open it first.", config, style="error")
            return False

    if enemies_present and try_monster_move_block(state, config):
        return True

    if retreat:
        state["room"] = room - 1
        display_text(f"You retreat to room {state['room']}/{state['rooms_in_floor']}.", config)
        state["current_enemies"] = []
        if state.get("active_summon"):
            display_text("Your summoned companion fades away between rooms.", config)
        state["active_summon"] = None
        on_enter_new_room(state, config)
        spawn_room_encounter(state, config)
        return False

    if room < last_room:
        state["room"] = room + 1
        display_text(f"You move to room {state['room']}/{state['rooms_in_floor']}.", config)
        state["current_enemies"] = []
        if state.get("active_summon"):
            display_text("Your summoned companion fades away between rooms.", config)
        state["active_summon"] = None
        on_enter_new_room(state, config)
        spawn_room_encounter(state, config)
        return False

    state["day"] += FLOOR_CLEAR_DAY_COST
    state["floors_cleared"] += 1
    display_text(f"Floor {state['floor']} cleared. (+1 day)", config)

    if int(state["floor"]) >= FLOOR_TARGET:
        state["won"] = True
        return False

    state["floor"] += 1
    state["room"] = 1
    state["rooms_in_floor"] = random.randint(ROOMS_PER_FLOOR_MIN, ROOMS_PER_FLOOR_MAX)
    state["cleared_rooms"] = []
    state["room_chests"] = {}
    state["room_doors"] = {}
    state["room_encounters"] = {}
    state["room_shops"] = {}
    state["room_ground_items"] = {}
    state["current_enemies"] = []
    if state.get("active_summon"):
        display_text("Your summoned companion fades away between floors.", config)
    state["active_summon"] = None
    on_enter_new_room(state, config)
    display_text(f"Descending to floor {state['floor']}...", config, style="title")
    spawn_room_encounter(state, config)
    return False


def advance_room_or_floor(state: dict, config: EngineConfig) -> None:
    move_between_rooms(state, config, retreat=False)


def run_game_loop(state: dict, config: EngineConfig) -> None:
    if "floor" not in state:
        state.update(make_new_game_state())
    if not state.get("current_enemies"):
        spawn_room_encounter(state, config)

    while not game_over(state):
        action = system_menu(state, config)
        in_battle = bool(state.get("current_enemies"))
        consumed_turn = False

        if action == "Character":
            show_character_menu(state, config)
        elif action == "Inventory":
            consumed_turn = use_item(state, config, in_battle=in_battle)
        elif action == "Equipment":
            show_equipment_menu(state, config)
        elif action == "Drop Item":
            show_drop_menu(state, config)
        elif action == "Shop":
            run_shop(state, config)
        elif action == "Next Room":
            consumed_turn = move_between_rooms(state, config, retreat=False)
        elif action == "Retreat":
            consumed_turn = move_between_rooms(state, config, retreat=True)
        elif action == "Open Chest":
            consumed_turn = try_open_chest(state, config)
        elif action == "Open Door":
            consumed_turn = try_open_door(state, config)
        elif action == "Advance":
            consumed_turn = advance_on_enemy(state, config)
        elif action == "Attack":
            consumed_turn = player_attack(state, config)
        elif action == "Spell":
            consumed_turn = cast_player_spell(state, config)

        if in_battle and consumed_turn and state.get("current_enemies") and not game_over(state):
            run_summon_phase(state, config)

        if in_battle and consumed_turn and state.get("current_enemies") and not game_over(state):
            run_enemy_phase(state, config)

        save_game(state)

    display_text("Game Ended", config, style="title")
    if state.get("won", False):
        display_text("You cleared the 10th floor.", config)
    elif state["health"] <= 0:
        display_text("You fell in the dungeon.", config, style="error")
    final_score = calculate_score(state)
    display_text(f"Final score: {final_score}", config)
    display_text(f"Final rank: {score_rank(final_score)}", config)
    wait_for_enter(config)
    save_game(state)


def run() -> None:
    run_space_survivor()


if __name__ == "__main__":
    try:
        run()
    except ScreenOverflowError as error:
        print(f"Render failed: {error}")
