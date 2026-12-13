"""Pure math: temperature distribution, bracket probabilities, fees, Kelly sizing.

No network calls here, so every rule the bot trades on can be unit-tested.
"""
import math
from dataclasses import dataclass

import config


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def sigma_for(hours_left: float) -> float:
    """Forecast uncertainty (deg F) as a function of hours until the climate day ends."""
    s = config.SIGMA_BASE + config.SIGMA_PER_HOUR * max(hours_left, 0.0)
    return min(max(s, config.SIGMA_MIN), config.SIGMA_MAX)


def temp_distribution(mu: float, sigma: float, floor: int | None = None) -> dict[int, float]:
    """P(final integer high == k), Normal(mu, sigma) discretised to whole degrees.

    If `floor` is given (the high already observed today), temperatures below it
    are impossible and the rest is renormalised.
    """
    lo, hi = int(math.floor(mu - 8 * sigma)) - 1, int(math.ceil(mu + 8 * sigma)) + 1
    if floor is not None:
        lo = min(lo, floor)
        hi = max(hi, floor + 1)
    dist = {}
    for k in range(lo, hi + 1):
        p = norm_cdf((k + 0.5 - mu) / sigma) - norm_cdf((k - 0.5 - mu) / sigma)
        if floor is not None and k < floor:
            p = 0.0
        dist[k] = p
    total = sum(dist.values())
    if total <= 0:
        # Forecast is far below what was already observed: all mass at the floor.
        return {floor: 1.0}
    return {k: p / total for k, p in dist.items()}


def bracket_prob(dist: dict[int, float], strike_type: str, floor_strike, cap_strike) -> float | None:
    """Probability the market resolves YES.

    Kalshi semantics, confirmed against live market titles:
      between: floor_strike <= T <= cap_strike   ("59 to 60" includes both)
      greater: T > floor_strike                  ("greater than 60" = 61 or above)
      less:    T < cap_strike                    ("less than 53" = 52 or below)
    """
    if strike_type == "between":
        return sum(p for k, p in dist.items() if floor_strike <= k <= cap_strike)
    if strike_type == "greater":
        return sum(p for k, p in dist.items() if k > floor_strike)
    if strike_type == "less":
        return sum(p for k, p in dist.items() if k < cap_strike)
    return None


def taker_fee(price: float, count: int) -> float:
    """Kalshi quadratic fee, rounded up to the next cent for the whole order."""
    raw = config.FEE_RATE * count * price * (1.0 - price)
    return math.ceil(raw * 100 - 1e-9) / 100.0


def kelly_fraction(q: float, cost: float) -> float:
    """Full-Kelly fraction of bankroll for a contract that costs `cost` and pays $1 with prob q."""
    if cost <= 0 or cost >= 1:
        return 0.0
    return max((q - cost) / (1.0 - cost), 0.0)


@dataclass
class Sizing:
    count: int
    fee: float
    cost: float          # total dollars out, fee included
    edge: float          # q - effective price per contract
    kelly_full: float


def size_order(q: float, price: float, bankroll: float, room: float, ask_size: float,
               min_edge: float | None = None) -> Sizing | None:
    """Quarter-Kelly size, capped by `room` dollars and visible liquidity.

    Returns None when no whole contract clears the minimum edge after fees.
    """
    min_edge = config.MIN_EDGE if min_edge is None else min_edge
    # First pass: per-contract fee before rounding.
    approx_eff = price + config.FEE_RATE * price * (1.0 - price)
    f_full = kelly_fraction(q, approx_eff)
    stake = min(config.KELLY_FRACTION * f_full * bankroll, room)
    count = int(min(stake // approx_eff, math.floor(ask_size)))
    while count >= 1:
        fee = taker_fee(price, count)
        cost = price * count + fee
        eff = cost / count
        edge = q - eff
        if edge >= min_edge and cost <= room + 1e-9:
            return Sizing(count, fee, round(cost, 4), edge, f_full)
        count -= 1
    return None


def implied_mean(markets: list[dict]) -> float | None:
    """Rough market-implied expected high, from bracket midpoints. Used only as a sanity check."""
    pts, ws = [], []
    for m in markets:
        if m["yes_ask"] - m["yes_bid"] > 0.5:   # no real quotes on this bracket
            continue
        mid = m["mid"]
        st = m["strike_type"]
        if st == "between":
            c = (m["floor_strike"] + m["cap_strike"]) / 2.0
        elif st == "greater":
            c = m["floor_strike"] + 1.5
        elif st == "less":
            c = m["cap_strike"] - 1.5
        else:
            continue
        pts.append(c)
        ws.append(mid)
    tot = sum(ws)
    if tot <= 0:
        return None
    return sum(c * w for c, w in zip(pts, ws)) / tot
