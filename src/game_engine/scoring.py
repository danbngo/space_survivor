def calculate_score(state: dict) -> int:
    if not state.get("won", False):
        return 0
    days = max(1, int(state.get("day", 1)))
    return int(1000 / days)


def score_rank(score: int) -> str:
    if score <= 0:
        return "Not Cleared"
    if score < 40:
        return "Lost Wanderer"
    if score < 70:
        return "Tunnel Scout"
    if score < 100:
        return "Crypt Delver"
    if score < 150:
        return "Dungeon Stalker"
    if score < 220:
        return "Relic Hunter"
    return "Warden of the Deep"
