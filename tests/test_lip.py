import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import research.lip_live as lip  # noqa: E402
from research.lip_scan import side_stats  # noqa: E402

NOW = 1_800_000_000          # 2027-01-15
DAY = 86400


def iso(t):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(t, timezone.utc).isoformat().replace("+00:00", "Z")


class FakeKalshi:
    authed = True

    def __init__(self):
        # YES side: 1000 contracts bid at 0.01 (cheap side). NO side: deep at 0.97-0.98.
        self.yes = [["0.0100", "1000"]]
        self.no = [["0.9800", "600"], ["0.9700", "600"]]
        self.orders, self.calls, self.n = {}, [], 0

    def _req(self, method, path, params=None, body=None, auth=False):
        self.calls.append((method, path, body))
        if path == "/incentive_programs":
            return {"incentive_programs": [{
                "market_ticker": "M1", "series_ticker": "S1", "start_date": iso(NOW - 3 * DAY),
                "end_date": iso(NOW + 4 * DAY), "period_reward": 7 * 100 * 10000,      # $100/day
                "target_size_fp": "1000", "discount_factor_bps": 5000}]}
        if path == "/markets/orderbooks":
            yes = [list(l) for l in self.yes]
            for o in self.orders.values():                 # our resting YES bids show in the book
                if o["status"] == "resting" and o["side"] == "bid":
                    yes.append([o["price"], str(o["count"] - o["filled"])])
            return {"orderbooks": [{"ticker": "M1", "orderbook_fp": {"yes_dollars": yes, "no_dollars": self.no}}]}
        if path == "/markets":
            return {"markets": [{"ticker": "M1", "status": "active", "close_time": iso(NOW + 20 * DAY),
                                 "title": "Test market", "yes_sub_title": "Above 1"}]}
        if path == "/portfolio/balance":
            return {"balance": 2000}
        if method == "POST":
            self.n += 1
            oid = f"o{self.n}"
            self.orders[oid] = {"status": "resting", "side": body["side"], "price": body["price"],
                                "count": int(body["count"]), "filled": 0}
            return {"order_id": oid}
        if method == "DELETE":
            self.orders[path.rsplit("/", 1)[1]]["status"] = "canceled"
            return {}
        if path.startswith("/portfolio/orders/"):
            o = self.orders[path.rsplit("/", 1)[1]]
            return {"order": {"status": o["status"], "fill_count_fp": f"{o['filled']:.2f}"}}
        raise AssertionError(path)


CFG = {**lip.DEFAULT_CFG, "live": True, "per_market": 5.0, "total_budget": 15.0}


def test_side_stats_follows_kalshi_walk():
    # target 1000: reference is where the running total first reaches 200
    q, ref, score, top = side_stats([("0.30", "100"), ("0.29", "150"), ("0.28", "900")], 1000, 0.5)
    assert q and ref == 0.29 and top == 0.30
    assert abs(score - (100 + 150 + 0.5 * 900)) < 1e-9      # the whole last level counts


def test_places_cheap_side_then_keeps_it(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    k = FakeKalshi()
    st, picked = lip.run(k, CFG, now=NOW)
    assert len(picked) == 1 and picked[0]["side"] == "yes" and picked[0]["price"] == 0.01
    posts = [c for c in k.calls if c[0] == "POST"]
    assert len(posts) == 1
    body = posts[0][2]
    assert body["side"] == "bid" and body["post_only"] and body["count"] == "500"     # $5 at 1 cent
    assert body["expiration_time"] <= NOW + 4 * DAY
    # share = 500 / (1000 + 500) of the YES side, half the $100/day pool -> about $16.67/day
    assert abs(picked[0]["est_usd_day"] - 16.67) < 0.01

    # second run with the same book: our own order is taken out before scoring, so nothing changes
    k.calls.clear()
    lip.run(k, CFG, now=NOW + 1800)
    assert not [c for c in k.calls if c[0] in ("POST", "DELETE")]


def test_fill_stops_quoting_that_market(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    k = FakeKalshi()
    lip.run(k, CFG, now=NOW)
    oid = next(iter(k.orders))
    k.orders[oid]["filled"] = 200                      # someone sold us 200 contracts
    st, picked = lip.run(k, CFG, now=NOW + 1800)
    assert st["filled"]["M1"]["count"] == 200
    assert k.orders[oid]["status"] == "canceled" and not picked
    assert not st["orders"]


def test_plan_only_sends_nothing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    k = FakeKalshi()
    lip.run(k, {**CFG, "live": False}, now=NOW)
    assert not [c for c in k.calls if c[0] in ("POST", "DELETE")]
    assert "plan only" in open("state/lip.md").read()


def test_skips_markets_closing_soon(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    k = FakeKalshi()
    st, picked = lip.run(k, {**CFG, "min_hours_to_close": 21 * 24}, now=NOW)
    assert not picked
