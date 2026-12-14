import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import research.maker_live as ml  # noqa: E402


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat().replace("+00:00", "Z")


class FakeKalshi:
    def __init__(self, clock, close, fills, result):
        self.clock, self.close, self.fills, self.result = clock, close, fills, result
        self.orders, self.calls = {}, []

    def _req(self, method, path, params=None, body=None, auth=False):
        self.calls.append((method, path, body))
        settled = self.clock.t > self.close + 60
        if path == "/markets" and params["series_ticker"] == "KXBTC15M":
            return {"markets": [] if self.clock.t >= self.close else
                    [{"ticker": "T1", "close_time": iso(self.close)}]}
        if path == "/markets":
            return {"markets": []}
        if path == "/markets/T1":
            return {"market": {"yes_bid_dollars": "0.4800", "yes_ask_dollars": "0.4900",
                               "result": self.result if settled else ""}}
        if method == "POST":
            oid = f"o{len(self.orders)}"
            side = "yes" if body["side"] == "bid" else "no"
            self.orders[oid] = {"status": "executed" if self.fills[side] else "canceled",
                                "fill_count_fp": "1.00" if self.fills[side] else "0.00",
                                "maker_fees_dollars": "0.0100" if self.fills[side] else "0",
                                "taker_fees_dollars": "0", "yes_price_dollars": body["price"]}
            return {"order_id": oid}
        if path.startswith("/portfolio/orders/"):
            return {"order": self.orders[path.rsplit("/", 1)[1]]}
        raise AssertionError(path)


class Clock:
    def __init__(self, t):
        self.t = t

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


def run(tmp_path, fills, result):
    ml.LOG = str(tmp_path / "log.csv")
    c = Clock(1_000_000)
    k = FakeKalshi(c, c.t + 12 * 60, fills, result)
    m = ml.Maker(k, clock=c, sleep=c.sleep)
    m.run(5)
    return m, k


def test_both_sides_fill_locks_spread(tmp_path):
    m, k = run(tmp_path, {"yes": True, "no": True}, "no")
    posts = [b for meth, p, b in k.calls if meth == "POST"]
    assert {b["side"] for b in posts} == {"bid", "ask"}
    assert all(b["post_only"] and b["time_in_force"] == "good_till_canceled" for b in posts)
    assert {b["price"] for b in posts} == {"0.4800", "0.4900"}
    # paid 0.48 (YES) + 0.51 (NO) + 0.02 fees = 1.01 for a sure 1.00
    assert abs(m.pnl - (-0.01)) < 1e-9


def test_one_side_fill_is_a_bet(tmp_path):
    m, _ = run(tmp_path, {"yes": True, "no": False}, "yes")
    assert abs(m.pnl - (1 - 0.48 - 0.01)) < 1e-9


def test_stops_after_max_loss(tmp_path):
    ml.LOG = str(tmp_path / "log.csv")
    c = Clock(1_000_000)
    k = FakeKalshi(c, c.t + 12 * 60, {"yes": True, "no": False}, "no")
    m = ml.Maker(k, clock=c, sleep=c.sleep)
    m.pnl = -ml.MAX_LOSS
    m.run(5)
    assert not [1 for meth, p, b in k.calls if meth == "POST"]
