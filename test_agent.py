from datetime import datetime, timezone
from agent import build_pack, passes_rules, expected_value

NOW = datetime(2026, 12, 28, 4, 0, tzinfo=timezone.utc)
base = {"title": "x", "platform": "p", "reward_usd": 100, "winners": 10,
        "entrants": 100, "entry_fee_usd": 0, "ai_policy": "agent_allowed",
        "deadline": "2027-01-05T00:00:00Z", "est_hours": 1}

assert passes_rules(base, NOW)[0]
assert not passes_rules({**base, "entry_fee_usd": 1}, NOW)[0]
assert not passes_rules({**base, "ai_policy": "human_only"}, NOW)[0]
assert not passes_rules({**base, "requires_wager": True}, NOW)[0]
assert not passes_rules({**base, "deadline": "2026-12-28T20:00:00Z"}, NOW)[0]
assert expected_value(base) == 10.0
pack = build_pack([base, {**base, "title": "paid", "entry_fee_usd": 5}], NOW)
assert "submit / skip" in pack and "paid (entry fee)" in pack
print("all tests passed")
