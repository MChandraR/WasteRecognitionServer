from typing import Optional


def get_active_scenario_context(db) -> tuple[Optional[str], Optional[str], Optional[int]]:
    """
    Mengambil (scenario_id, round_id, round_number) dari skenario & ronde aktif di MongoDB.
    Mengembalikan (None, None, None) jika belum ada skenario aktif.
    """
    active_scenario = db["scenarios"].find_one({"status": "active"}, sort=[("created_at", -1)])
    if not active_scenario:
        return None, None, None

    scenario_id = str(active_scenario["_id"])
    rounds = active_scenario.get("rounds", [])
    active_round = next((r for r in reversed(rounds) if r.get("status") == "active"), None)
    if not active_round and rounds:
        active_round = rounds[-1]

    if not active_round:
        return scenario_id, None, None

    return scenario_id, active_round.get("round_id"), active_round.get("round_number")


def build_scenario_filter(
    scenario_id: Optional[str] = None,
    round_id: Optional[str] = None,
) -> dict:
    query = {}
    if scenario_id:
        query["scenario_id"] = scenario_id
    if round_id:
        query["round_id"] = round_id
    return query
