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
