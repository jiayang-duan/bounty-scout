# Bounty Scout — Fly.io Hack-mas 2026 entry

A personal agent that lives on a Fly.io Sprite and hunts only **free,
AI-allowed** bounty tasks: it filters out entry fees, wagering, and
human-only contests, ranks survivors by expected value
(pool × win probability ÷ hours), and delivers a daily noon
confirmation pack through a Sprites connector — so the service key
never enters the Sprite. The human replies "submit / skip / change
what?"; the agent never submits, pays, or touches a wallet itself.

## Run it
    python3 agent.py            # uses tasks.json (real listings, 2026-12-28)
    python3 test_agent.py       # self-test: all tests passed

Without `CONNECTOR_URL` it runs in demo mode and prints the pack.
With `CONNECTOR_URL` set to a Sprites connector gateway endpoint, it
delivers the pack through that connector instead.

## How it decides
- Hard filters first: entry fee, wagering, human-only contests, and
  deadlines under 24 hours are dropped, with the reason shown.
- Survivors are ranked by expected value: pool × win probability ÷ hours.
- The output is a short confirmation pack, not an automatic submission.
  A human always makes the final submit / skip call.
