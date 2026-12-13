import math

import pytest

import config
import model
from weather import climate_day, event_date, station_id
from zoneinfo import ZoneInfo
from datetime import date, datetime, timezone


def test_distribution_sums_to_one():
    d = model.temp_distribution(54.0, 2.5)
    assert abs(sum(d.values()) - 1) < 1e-9


def test_floor_removes_impossible_temps():
    d = model.temp_distribution(50.0, 2.0, floor=52)
    assert all(p == 0 for k, p in d.items() if k < 52)
    assert abs(sum(d.values()) - 1) < 1e-9


def test_floor_far_above_forecast_puts_mass_at_floor():
    d = model.temp_distribution(40.0, 1.2, floor=60)
    assert d[60] > 0.99


def test_bracket_semantics_match_kalshi():
    # Live NYC event: less 53, between 53-54, 55-56, 57-58, 59-60, greater 60
    d = model.temp_distribution(55.2, 2.0)
    brackets = [("less", None, 53), ("between", 53, 54), ("between", 55, 56),
                ("between", 57, 58), ("between", 59, 60), ("greater", 60, None)]
    total = sum(model.bracket_prob(d, st, lo, hi) for st, lo, hi in brackets)
    assert abs(total - 1) < 1e-9
    # all-mass-on-55 check: "between 55 and 56" must include 55
    d55 = {55: 1.0}
    assert model.bracket_prob(d55, "between", 55, 56) == 1.0
    assert model.bracket_prob(d55, "greater", 55, None) == 0.0   # >55 means 56+
    assert model.bracket_prob(d55, "less", None, 55) == 0.0      # <55 means 54-
    assert model.bracket_prob({61: 1.0}, "greater", 60, None) == 1.0


def test_fee_rounds_up_to_cent():
    # 0.07 * 10 * 0.3 * 0.7 = 0.147 -> 0.15
    assert model.taker_fee(0.30, 10) == 0.15
    assert model.taker_fee(0.50, 1) == 0.02     # 0.0175 -> 0.02


def test_kelly_formula():
    assert model.kelly_fraction(0.40, 0.30) == pytest.approx(0.10 / 0.70)
    assert model.kelly_fraction(0.30, 0.40) == 0.0


def test_size_order_respects_caps_and_edge():
    s = model.size_order(q=0.60, price=0.40, bankroll=20.0, room=4.0, ask_size=1000)
    assert s is not None
    assert s.cost <= 4.0 + 1e-9
    assert s.edge >= config.MIN_EDGE
    # quarter Kelly of a 20 bankroll: f_full ~0.31 -> stake ~$1.55 -> 3 contracts
    assert s.count == 3


def test_size_order_rejects_thin_edge():
    assert model.size_order(q=0.43, price=0.40, bankroll=20.0, room=4.0, ask_size=1000) is None


def test_size_order_limited_by_liquidity():
    s = model.size_order(q=0.90, price=0.40, bankroll=20.0, room=4.0, ask_size=2)
    assert s.count == 2


def test_sigma_clamped():
    assert model.sigma_for(0) == max(config.SIGMA_BASE, config.SIGMA_MIN)
    assert model.sigma_for(1000) == config.SIGMA_MAX


def test_climate_day_uses_standard_time_in_summer():
    start, end = climate_day(date(2026, 7, 4), ZoneInfo("America/New_York"))
    assert start == datetime(2026, 7, 4, 5, 0, tzinfo=timezone.utc)   # midnight EST = 1am EDT
    assert (end - start).total_seconds() == 86400


def test_parsers():
    assert event_date("KXHIGHNY-26DEC13") == date(2026, 12, 13)
    assert station_id("recorded at New York City (CLINYC) for Dec 13") == "KNYC"
    assert station_id("recorded at Washington DC (CLIDCA)") == "KDCA"
    assert station_id("no code here") is None
