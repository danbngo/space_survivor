from pathlib import Path

SAVE_DIR = Path("saves")
MAX_SAVE_SLOTS = 5
DEFAULT_SAVE_NAME = "quicksave"

FLOOR_TARGET = 10
ROOMS_PER_FLOOR_MIN = 10
ROOMS_PER_FLOOR_MAX = 20
ROOM_MONSTER_CHANCE = 0.50
ROOM_MONSTERS_MIN = 1
ROOM_MONSTERS_MAX = 5
ENEMY_DISTANCE_NEAR_CHANCE = 0.50
DOOR_SPAWN_CHANCE = 0.50
DOOR_TRAP_CHANCE = 0.25
SHOP_ROOM_CHANCE = 0.05

START_DAY = 1
START_HEALTH = 100
START_ENERGY = 100
START_HUNGER = 0
MAX_HUNGER = 100
START_GOLD = 0
START_STRENGTH = 10
START_DEXTERITY = 10
START_INTELLIGENCE = 10
START_PERCEPTION = 10
START_EVASION = 0
START_LEVEL = 1
START_EXP = 0

LEVEL_UP_BASE_COST = 100
LEVEL_UP_STAT_GAIN = 1
LEVEL_UP_VITAL_GAIN = 10

HP_POTION_MIN = 50
HP_POTION_MAX = 100
ENERGY_POTION_MIN = 50
ENERGY_POTION_MAX = 100
RATION_RESTORE_MIN = 50
RATION_RESTORE_MAX = 100

BEDROLL_DAY_COST = 1
FLOOR_CLEAR_DAY_COST = 1

MONSTER_GOLD_DROP_CHANCE = 0.35
MONSTER_ITEM_DROP_CHANCE = 0.20
MONSTER_MOVE_BLOCK_CHANCE = 0.50
MONSTER_GEAR_DROP_CHANCE = 0.20
MONSTER_WEAPON_SPAWN_CHANCE = 0.35
COUNTERATTACK_CHANCE = 0.50

CHEST_SPAWN_CHANCE = 0.45
CHEST_LOCK_CHANCE = 0.50
CHEST_TRAP_CHANCE = 0.50
CHEST_ITEMS_MIN = 1
CHEST_ITEMS_MAX = 5
CHEST_GOLD_MIN = 10
CHEST_GOLD_PER_LEVEL_MAX = 10
CHEST_TRAP_DAMAGE_MIN = 1
CHEST_GEAR_CHANCE = 0.35

HUNGER_ROOM_TICK_MIN = 5
HUNGER_ROOM_TICK_MAX = 10
HUNGER_STARVE_DAMAGE_MIN = 5
HUNGER_STARVE_DAMAGE_MAX = 10
INVENTORY_SLOT_LIMIT = 10

GEAR_PRICE_PER_RATING = 20
GEAR_PRICE_BASE = 10

EVASION_MAX_CHANCE = 90
SUMMON_WOLF_HEALTH = 50
SUMMON_WOLF_STRENGTH = 10
SUMMON_WOLF_DEXTERITY = 10
SUMMON_WOLF_PERCEPTION = 10
SUMMON_WOLF_INTELLIGENCE = 10

PLAYER_EQUIPMENT_SLOTS = ["head", "body", "wrists", "feet", "cloak", "l_hand", "r_hand"]

ARMOR_LIBRARY = [
	{"name": "Iron Helmet", "slot": "head", "defense": "ac"},
	{"name": "Chain Armor", "slot": "body", "defense": "ac"},
	{"name": "Steel Gauntlets", "slot": "wrists", "defense": "ac"},
	{"name": "Plated Boots", "slot": "feet", "defense": "ac"},
	{"name": "Apprentice Hat", "slot": "head", "defense": "mr"},
	{"name": "Runed Robe", "slot": "body", "defense": "mr"},
	{"name": "Silk Gloves", "slot": "wrists", "defense": "mr"},
	{"name": "Mystic Sandals", "slot": "feet", "defense": "mr"},
	{"name": "Shadow Cloak", "slot": "cloak", "defense": "evasion"},
	{"name": "Hunter Cloak", "slot": "cloak", "defense": "evasion"},
	{"name": "Veil Cloak", "slot": "cloak", "defense": "evasion"},
]

WEAPON_LIBRARY = [
	{
		"name": "Dagger",
		"weapon_type": "dagger",
		"hands_required": 1,
		"can_hit_far": False,
		"damage_kind": "physical",
	},
	{
		"name": "Sword",
		"weapon_type": "sword",
		"hands_required": 1,
		"can_hit_far": False,
		"damage_kind": "physical",
	},
	{
		"name": "Shield",
		"weapon_type": "shield",
		"hands_required": 1,
		"can_hit_far": False,
		"damage_kind": "physical",
	},
	{
		"name": "Axe",
		"weapon_type": "axe",
		"hands_required": 1,
		"can_hit_far": False,
		"damage_kind": "physical",
	},
	{
		"name": "Mace",
		"weapon_type": "mace",
		"hands_required": 1,
		"can_hit_far": False,
		"damage_kind": "physical",
	},
	{
		"name": "Sling",
		"weapon_type": "sling",
		"hands_required": 1,
		"can_hit_far": True,
		"damage_kind": "physical",
	},
	{
		"name": "Wand",
		"weapon_type": "wand",
		"hands_required": 1,
		"can_hit_far": True,
		"damage_kind": "magic",
		"no_counter_trigger": False,
	},
	{
		"name": "Spear",
		"weapon_type": "spear",
		"hands_required": 1,
		"can_hit_far": False,
		"damage_kind": "physical",
		"no_counter_trigger": True,
	},
	{
		"name": "Claymore",
		"weapon_type": "claymore",
		"hands_required": 2,
		"can_hit_far": False,
		"damage_kind": "physical",
		"no_counter_trigger": False,
	},
	{
		"name": "Bow",
		"weapon_type": "bow",
		"hands_required": 2,
		"can_hit_far": True,
		"damage_kind": "physical",
	},
	{
		"name": "Greataxe",
		"weapon_type": "greataxe",
		"hands_required": 2,
		"can_hit_far": False,
		"damage_kind": "physical",
		"no_counter_trigger": False,
	},
	{
		"name": "Glaive",
		"weapon_type": "glaive",
		"hands_required": 2,
		"can_hit_far": False,
		"damage_kind": "physical",
		"no_counter_trigger": True,
	},
	{
		"name": "Quarterstaff",
		"weapon_type": "quarterstaff",
		"hands_required": 2,
		"can_hit_far": True,
		"damage_kind": "magic",
		"no_counter_trigger": False,
	},
]

SPELL_HEAL_COST = 25
SPELL_HEAL_MIN = 50
SPELL_HEAL_MAX = 100

SPELL_MAGIC_MISSILE_COST = 10
SPELL_MAGIC_MISSILE_MIN = 25
SPELL_MAGIC_MISSILE_MAX = 50

SPELL_FIREBALL_COST = 50
SPELL_FIREBALL_MAIN_MIN = 25
SPELL_FIREBALL_MAIN_MAX = 100
SPELL_FIREBALL_SPLASH_MIN = 10
SPELL_FIREBALL_SPLASH_MAX = 25

SPELL_TELEPORT_COST = 25
SPELL_TELEPORT_BACK_CHANCE = 0.50
SPELL_SUMMON_ANIMAL_COST = 35
SPELL_CLAIRVOYANCE_COST = 25
SPELL_BLINK_COST = 10

SPELL_LIBRARY = {
	"heal": {
		"name": "Heal",
		"cost": SPELL_HEAL_COST,
	},
	"magic_missile": {
		"name": "Magic Missile",
		"cost": SPELL_MAGIC_MISSILE_COST,
	},
	"fireball": {
		"name": "Fireball",
		"cost": SPELL_FIREBALL_COST,
	},
	"teleport": {
		"name": "Teleport",
		"cost": SPELL_TELEPORT_COST,
	},
	"summon_animal": {
		"name": "Summon Animal",
		"cost": SPELL_SUMMON_ANIMAL_COST,
	},
	"clairvoyance": {
		"name": "Clairvoyance",
		"cost": SPELL_CLAIRVOYANCE_COST,
	},
	"blink": {
		"name": "Blink",
		"cost": SPELL_BLINK_COST,
	},
}

SPELLBOOK_SPELL_MAP = {
	"spellbook_heal": "heal",
	"spellbook_magic_missile": "magic_missile",
	"spellbook_fireball": "fireball",
	"spellbook_teleport": "teleport",
	"spellbook_summon_animal": "summon_animal",
	"spellbook_clairvoyance": "clairvoyance",
	"spellbook_blink": "blink",
}

ITEM_LIBRARY = {
	"hp_potion": {
		"name": "HP Potion",
		"battle_ok": True,
		"outside_ok": True,
		"base_value": 30,
	},
	"energy_potion": {
		"name": "Energy Potion",
		"battle_ok": True,
		"outside_ok": True,
		"base_value": 30,
	},
	"ration": {
		"name": "Ration",
		"battle_ok": False,
		"outside_ok": True,
		"base_value": 15,
	},
	"bedroll": {
		"name": "Bedroll",
		"battle_ok": False,
		"outside_ok": True,
		"base_value": 50,
	},
	"spellbook_heal": {
		"name": "Spellbook: Heal",
		"battle_ok": False,
		"outside_ok": False,
		"base_value": 120,
	},
	"spellbook_magic_missile": {
		"name": "Spellbook: Magic Missile",
		"battle_ok": False,
		"outside_ok": False,
		"base_value": 120,
	},
	"spellbook_fireball": {
		"name": "Spellbook: Fireball",
		"battle_ok": False,
		"outside_ok": False,
		"base_value": 160,
	},
	"spellbook_teleport": {
		"name": "Spellbook: Teleport",
		"battle_ok": False,
		"outside_ok": False,
		"base_value": 160,
	},
	"spellbook_summon_animal": {
		"name": "Spellbook: Summon Animal",
		"battle_ok": False,
		"outside_ok": False,
		"base_value": 180,
	},
	"spellbook_clairvoyance": {
		"name": "Spellbook: Clairvoyance",
		"battle_ok": False,
		"outside_ok": False,
		"base_value": 160,
	},
	"spellbook_blink": {
		"name": "Spellbook: Blink",
		"battle_ok": False,
		"outside_ok": False,
		"base_value": 120,
	},
}

CHEST_ITEM_POOL = [
	"hp_potion",
	"energy_potion",
	"ration",
	"bedroll",
	"spellbook_heal",
	"spellbook_magic_missile",
	"spellbook_fireball",
	"spellbook_teleport",
	"spellbook_summon_animal",
	"spellbook_clairvoyance",
	"spellbook_blink",
]

MONSTER_LIBRARY = [
	{
		"name": "Goblin",
		"min_floor": 1,
		"max_floor": 3,
		"health": 35,
		"energy": 20,
		"strength": 8,
		"dexterity": 9,
		"intelligence": 4,
		"exp": 35,
		"max_gold": 25,
		"item_drops": ["hp_potion", "ration"],
		"spells": [],
		"ai": "melee",
		"perception": 7,
		"ac": 2,
		"mr": 0,
		"weapon_spawn": True,
		"tags": ["humanoid", "vocal"],
	},
	{
		"name": "Skeleton",
		"min_floor": 1,
		"max_floor": 4,
		"health": 45,
		"energy": 20,
		"strength": 10,
		"dexterity": 8,
		"intelligence": 3,
		"exp": 45,
		"max_gold": 30,
		"item_drops": ["energy_potion"],
		"spells": [],
		"ai": "melee",
		"perception": 8,
		"ac": 3,
		"mr": 1,
		"weapon_spawn": False,
		"tags": ["humanoid", "warrior", "blind"],
	},
	{
		"name": "Cultist",
		"min_floor": 2,
		"max_floor": 6,
		"health": 55,
		"energy": 60,
		"strength": 9,
		"dexterity": 10,
		"intelligence": 12,
		"exp": 60,
		"max_gold": 45,
		"item_drops": ["hp_potion", "energy_potion", "spellbook_magic_missile"],
		"spells": ["magic_missile", "heal"],
		"ai": "ranged",
		"perception": 11,
		"ac": 1,
		"mr": 4,
		"weapon_spawn": True,
		"tags": ["humanoid", "mage", "vocal"],
	},
	{
		"name": "Orc Brute",
		"min_floor": 3,
		"max_floor": 7,
		"health": 90,
		"energy": 25,
		"strength": 16,
		"dexterity": 7,
		"intelligence": 5,
		"exp": 85,
		"max_gold": 60,
		"item_drops": ["ration"],
		"spells": [],
		"ai": "melee",
		"perception": 9,
		"ac": 4,
		"mr": 1,
		"weapon_spawn": False,
		"tags": ["humanoid", "warrior"],
	},
	{
		"name": "Fire Mage",
		"min_floor": 5,
		"max_floor": 10,
		"health": 70,
		"energy": 120,
		"strength": 8,
		"dexterity": 11,
		"intelligence": 18,
		"exp": 120,
		"max_gold": 90,
		"item_drops": ["energy_potion", "bedroll", "spellbook_fireball"],
		"spells": ["magic_missile", "fireball", "heal"],
		"ai": "ranged",
		"perception": 14,
		"ac": 2,
		"mr": 8,
		"weapon_spawn": True,
		"tags": ["humanoid", "mage", "immobile"],
	},
	{
		"name": "Shadow Stalker",
		"min_floor": 6,
		"max_floor": 10,
		"health": 85,
		"energy": 90,
		"strength": 14,
		"dexterity": 18,
		"intelligence": 12,
		"exp": 150,
		"max_gold": 120,
		"item_drops": ["hp_potion", "energy_potion", "spellbook_teleport"],
		"spells": ["teleport", "magic_missile"],
		"ai": "melee",
		"perception": 16,
		"ac": 5,
		"mr": 5,
		"weapon_spawn": True,
		"tags": ["humanoid", "archer", "intangible", "deaf"],
	},
	{
		"name": "Dragon Whelp",
		"min_floor": 8,
		"max_floor": 10,
		"health": 140,
		"energy": 100,
		"strength": 22,
		"dexterity": 12,
		"intelligence": 14,
		"exp": 220,
		"max_gold": 180,
		"item_drops": ["bedroll", "hp_potion"],
		"spells": ["fireball"],
		"ai": "ranged",
		"perception": 15,
		"ac": 8,
		"mr": 6,
		"weapon_spawn": False,
		"tags": ["flying", "vocal"],
	},
]
