"""One-off manual bet requested by the user: buy DOLLARS of SIDE on TICKER right now (IOC at the ask).
Funds the market's exchange shard first if needed."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kalshi import Kalshi, f_or  # noqa: E402
from research.crypto_live import fee, sweep, transfer  # noqa: E402

k = Kalshi.from_env()
tk, side, dollars = os.environ["TICKER"], os.environ["SIDE"], float(os.environ["DOLLARS"])
m = k.market(tk)
if side == "sweep":                       # move DOLLARS from this market's shard back to the main balance
    shard = int(m.get("exchange_index") or 0)
    if dollars > 0:
        transfer(k, dollars, 0, from_shard=shard)
    else:                                 # 0 = everything that is there
        sweep(k, shard)
    sys.exit(0)
yb, ya = f_or(m.get("yes_bid_dollars"), 0), f_or(m.get("yes_ask_dollars"), 0)
price = min(round((ya if side == "yes" else 1 - yb) + 0.03, 2), 0.95)   # 3c cushion: IOC fills at the best price available
n = max(1, math.floor(dollars / (price + fee(price))))
shard = int(m.get("exchange_index") or 0)
if shard:
    transfer(k, max(round(n * (price + fee(price)) + 0.02 - float(os.environ.get("ALREADY", 0)), 2), 0.01), shard)
r = k.buy(tk, side, n, price)
print(f"{tk}: asked for {n} {side.upper()} @ {price}, filled {r.get('fill_count')}, response {str(r)[:300]}")
