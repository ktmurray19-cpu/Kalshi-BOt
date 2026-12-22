# KalshiBot handoff

Read this first in any new chat about the bot. It is the single source of truth for what is
running, the rules, and what was decided. Keep it current: whoever changes something updates it.

Owner: Tighe. Time zone: Eastern (EST). Plain words, short answers, no em dashes.
Format for updates: what happened, what changed, what's next.

## Dec 16, 8:30 AM EST: crypto scanner back on after the Dec 15 pause. Reward orders stay off (live=false) until
the Dec 20-22 payout. Note: the crypto workflow's GitHub schedule fired no runs on Dec 15 before the pause; check it.

## What is running (as of Dec 14, 2026, 10 PM EST)

| Part | Status | Where |
|---|---|---|
| Weather bot | Paused (logs pretend trades only). Every weather strategy lost to the market. | `bot.py`, `config.py` (PAUSED) |
| Reward orders (Kalshi Liquidity Incentive Program) | LIVE but placing nothing: filled contracts now count against the $10 budget, and $14.96 is already filled, so no new orders | `research/lip_live.py`, settings `state/lip_config.json`, report `state/lip.md` |
| Crypto scanner (15-min BTC/ETH/SOL) | LIVE every 3 hours: bets 1 contract when the formula's edge beats the fee by 3c; max $5/run, $10/day; stops at -$3/run, -$5/day (Eastern day) | `research/crypto_live.py`, `.github/workflows/crypto_live.yml`, log `state/crypto_live.csv` |
| Bet-now runs | On request: splits a budget across the current 15-min markets | crypto_live workflow with mode `now` |
| One-off bet / move money back | `quick-bet` workflow (side yes/no, or sweep) | `research/quick_bet.py` |
| Account totals | Every 30 min: whole account, every shard, includes hand-placed bets | `tools/account.py` -> `state/account.json`, `state/account.csv` |
| Agent village feed | Every 30 min | `tools/village.py` -> `state/village.json` |

All of it runs in GitHub Actions (repo is public, so minutes are free). cron-job.org also
triggers the 30-min bot; its GitHub token expires around Dec 20 and Tighe must renew it.
Kalshi keys live only in GitHub secrets. Never ask for them or paste them.

## Things that bit us (do not repeat)

- Crypto markets trade on their own exchange shard (index 2). API orders there need cash moved
  first (`POST /portfolio/intra_exchange_instance_transfer`). Runs fund each bet, then sweep
  the shard's real balance back (`GET /portfolio/balance?exchange_index=2&subaccount=0`).
- Immediate-or-cancel orders at the exact ask often miss; the scanner allows up to 2c more
  while the edge still clears the minimum.
- Kalshi candle history is cut short near the close; stale quotes made a fake hourly PASS.
  Never trust a backtest quote older than 90 seconds.
- Live logs of a running GitHub job cannot be read until it finishes; cancelling to read
  leaves cash on the crypto shard (the next run sweeps it).

- Reward orders get filled right when news lands. Dec 15 ~1 AM EST: Avengers: Doomsday Rotten Tomatoes
  reviews came out and sellers hit our YES bids on Above 87 (62 @ 8c) and Above 90 (125 @ 4c), about $10,
  now worth ~1c. Before the fix, each fill freed budget for $10 of new orders. Avoid markets that resolve on a
  single news drop (review scores, counts) and do not raise the budget before the first payout.

## Research verdicts (walk-forward, after fees)

- 15-min crypto formula: BTC -6.3% (289 bets), learned model worse than Kalshi, cross-market
  +2.6% on 91 bets (not significant). No proven edge. The live scanner is a small, capped test.
- Weather, S&P/Nasdaq daily, sports: no edge (Kalshi as accurate as sharp books).
- Reward orders: real Kalshi program, ~$103k/day across ~5,600 markets; estimates move fast.
  First payout (around Dec 20-22) decides whether to scale.
- Tennis: free pre-match test planned for January (Australian Open).

## Live results so far

- Weather round: +$2.03 (9 bets, 3 won).
- Crypto: see `state/account.json` (realized_by_kind.crypto) and `state/crypto_live.csv`.
- Kalshi cash $31.93 plus $5.07 in open positions on Dec 14, 10 PM EST.
- A $5 reward order on Truth Social posts (140-159 this week) filled: we hold 100 YES at 5c, pays $100 if it lands.
- Hand bets count in `state/account.json` from Dec 12 on (Texas-Georgia -$15 on Dec 5 is listed, not counted).

## ALL TRADING OFF (Dec 21, 10 PM EST)

Crypto scanner disabled after the paper test failed (235 bets, -7.7%; 3c+ edge -30%). Reward orders off
(live=false). Weather paused. Nothing at risk. Since Dec 12: -$6.85 (crypto +7.04, weather +2.05,
reward fills -14.96, Giants -1). Turn nothing back on without Tighe's say-so and a new tested edge.

## Paper test (from Dec 18)

The scanner logs a pretend 1-contract bet on every 15-min market it checks (~270/day) to
`state/crypto_paper.csv`; the 30-min bot settles them from public data and writes `state/crypto_paper.md`.
No money. It reaches the 300-bet scale-up test in about 2 days instead of months.

## Decision Dec 16 (Tighe)

No scaling until the first reward payout (Dec 20-22) is in. Crypto stays at $10/day. Payout check scheduled Dec 21, 10:10 AM EST.

## Scale-up rule

Only add money after evidence: reward payouts bigger than losses from filled orders, and for
crypto about 300 settled bets beating Kalshi by 3%+ with t >= 2. Steps: $10 -> $25 -> $200.
