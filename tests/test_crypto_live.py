import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.crypto_live import decide, fee  # noqa: E402


def test_fee_matches_kalshi():
    assert fee(0.50) == 0.02 and fee(0.05) == 0.01


def test_buys_yes_when_price_well_above_target():
    # spot 0.3% above target with 10 min left and calm vol: formula says YES is likely; Kalshi at 0.55
    pick = decide(100_300, 0.00002, 100_000, 600, 0.54, 0.56)
    assert pick and pick[0] == "yes" and pick[1] == 0.56 and pick[4] >= 0.02


def test_no_bet_when_formula_agrees_with_kalshi():
    assert decide(100_000, 0.0001, 100_000, 600, 0.49, 0.51) is None


def test_buys_no_when_price_below_target():
    pick = decide(99_700, 0.00002, 100_000, 600, 0.44, 0.46)
    assert pick and pick[0] == "no" and pick[1] == 0.56


def test_daily_totals_from_log(tmp_path, monkeypatch):
    import research.crypto_live as cl
    monkeypatch.chdir(tmp_path)
    cl.write_row({"ticker": "A", "close_utc": "2026-12-15T06:00:00+00:00", "side": "no", "count": 2, "price": 0.40,
                  "fee": 0.02, "fair": 0.5, "kalshi_mid": 0.6, "edge": 0.05, "result": "yes", "pnl": -0.84})
    cl.write_row({"ticker": "B", "close_utc": "2026-12-15T04:00:00+00:00", "side": "no", "count": 1, "price": 0.30,
                  "fee": 0.02, "fair": 0.5, "kalshi_mid": 0.6, "edge": 0.05, "result": "no", "pnl": 0.68})
    spent, pnl = cl.today_so_far("2026-12-15")
    assert abs(spent - 0.84) < 1e-9 and abs(pnl + 0.84) < 1e-9
