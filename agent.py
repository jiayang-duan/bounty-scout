#!/usr/bin/env python3
"""Bounty Scout — a personal agent for Fly.io Hack-mas 2026.

Lives on a Sprite, wakes on a schedule (or HTTP poke), scans free
AI-friendly bounty listings, filters out anything that costs money,
requires wagering, or bans AI agents, ranks the rest by expected
value, and writes a noon confirmation pack for its human:
"submit / skip / change what?" — the human always makes the final call.

A Sprites connector is used to deliver the pack (e.g. file a GitHub
issue / drop it in Box) without the service key ever entering the
Sprite. Set CONNECTOR_URL to the connector gateway endpoint; without
it the agent runs in local demo mode and just prints the pack.

Stdlib only. No entry fees, no wallets, no passwords, ever.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

# Hard rules — a task failing any of these is never recommended.
def passes_rules(t, now):
    if t.get("entry_fee_usd", 0) > 0:
        return False, "entry fee"
    if t.get("requires_wager") or t.get("requires_principal"):
        return False, "wagering/principal"
    if t.get("ai_policy") not in ("agent_allowed", "ai_assist_disclosed"):
        return False, "AI not allowed"
    if t.get("deadline"):
        dl = datetime.fromisoformat(t["deadline"].replace("Z", "+00:00"))
        if (dl - now).total_seconds() < 24 * 3600:
            return False, "deadline < 24h"
    return True, "ok"

def expected_value(t):
    """Rough EV: prize pool x win probability / hours of work."""
    pool = float(t.get("reward_usd", 0))
    winners = max(1, int(t.get("winners", 1)))
    entrants = max(winners, int(t.get("entrants") or winners * 20))
    hours = max(0.25, float(t.get("est_hours", 2)))
    return pool * min(1.0, winners / entrants) / hours

def build_pack(tasks, now=None, top_n=3):
    now = now or datetime.now(timezone.utc)
    kept, dropped = [], []
    for t in tasks:
        ok, why = passes_rules(t, now)
        (kept if ok else dropped).append((t, why))
    kept.sort(key=lambda x: expected_value(x[0]), reverse=True)
    lines = [f"# Noon confirmation pack — {now:%Y-%m-%d}", ""]
    for i, (t, _) in enumerate(kept[:top_n], 1):
        lines += [
            f"## {i}. {t['title']} ({t['platform']})",
            f"- Pool ${t['reward_usd']} · {t.get('winners','?')} winners · "
            f"entrants {t.get('entrants') or 'unknown'} · deadline {t.get('deadline','?')}",
            f"- EV score {expected_value(t):.2f} · needs: {t.get('needs','-')}",
            f"- {t.get('url','')}",
            "- Reply: submit / skip / change what?",
            "",
        ]
    if dropped:
        lines.append("Filtered out: " + ", ".join(
            f"{t['title']} ({why})" for t, why in dropped))
    return "\n".join(lines)

def deliver(pack):
    """Deliver via a Sprites connector; the key stays off the Sprite."""
    url = os.environ.get("CONNECTOR_URL")
    if not url:
        print("[demo mode: no CONNECTOR_URL set]\n")
        print(pack)
        return "demo"
    req = urllib.request.Request(
        url, data=json.dumps({"title": "Bounty Scout noon pack",
                              "body": pack}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return f"connector:{r.status}"

def main(argv):
    src = argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(__file__), "tasks.json")
    with open(src) as f:
        tasks = json.load(f)
    pack = build_pack(tasks)
    print("delivered:", deliver(pack))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
