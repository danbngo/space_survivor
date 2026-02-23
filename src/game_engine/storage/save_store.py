import json
from datetime import datetime
from pathlib import Path
from textwrap import shorten

from ..constants import DEFAULT_SAVE_NAME, MAX_SAVE_SLOTS, SAVE_DIR
from ..utils.state_utils import normalize_loaded_state


def sanitize_save_name(name: str) -> str:
    cleaned = "".join(character for character in name if character.isalnum() or character in {"-", "_"})
    cleaned = cleaned.lower().strip("-_")
    return cleaned or DEFAULT_SAVE_NAME


def save_path(save_name: str) -> Path:
    return SAVE_DIR / f"{sanitize_save_name(save_name)}.json"


def list_save_paths() -> list[Path]:
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(SAVE_DIR.glob("*.json"), key=lambda item: item.stat().st_mtime, reverse=True)


def save_summaries() -> list[dict]:
    summaries: list[dict] = []
    for path in list_save_paths():
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        summaries.append(
            {
                "name": sanitize_save_name(payload.get("save_name", path.stem)),
                "captain": payload.get("captain_name", payload.get("adventurer_name", "Unknown Pilot")),
                "day": int(payload.get("day", 1)),
                "path": path,
                "saved_at": payload.get("saved_at", ""),
            }
        )
    return summaries[:MAX_SAVE_SLOTS]


def save_label(summary: dict) -> str:
    return shorten(
        f"{summary['name']} | Day {summary['day']} | {summary['captain']}",
        width=66,
        placeholder="...",
    )


def save_game(state: dict, *, save_name: str | None = None) -> bool:
    all_paths = list_save_paths()
    target_name = sanitize_save_name(save_name or state.get("save_name", DEFAULT_SAVE_NAME))
    existing_names = {path.stem for path in all_paths}
    if target_name not in existing_names and len(existing_names) >= MAX_SAVE_SLOTS:
        return False

    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    state["save_name"] = target_name
    state["saved_at"] = datetime.now().isoformat(timespec="seconds")
    save_path(target_name).write_text(json.dumps(state, indent=2), encoding="utf-8")
    return True


def load_game(save_name: str) -> dict | None:
    path = save_path(save_name)
    if not path.exists():
        return None
    loaded = json.loads(path.read_text(encoding="utf-8"))
    return normalize_loaded_state(loaded)
