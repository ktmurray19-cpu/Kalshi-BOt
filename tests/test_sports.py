from datetime import datetime, timezone

import pytest

from sports import fair_probs, match_game, team_matches


def test_team_matching():
    assert team_matches("Cleveland", "Cleveland Browns")
    assert team_matches("Mississippi St.", "Mississippi State Bulldogs")
    assert team_matches("Saint Louis", "Saint Louis Billikens")
    assert team_matches("Los Angeles R", "Los Angeles Rams")
    assert not team_matches("Los Angeles R", "Los Angeles Chargers")
    assert not team_matches("Atlanta", "Cleveland Browns")


def _game(home, away, t="2026-12-13T18:00:00Z", pin=(1.6, 2.5)):
    return {"commence_time": t, "home_team": home, "away_team": away,
            "bookmakers": [{"key": "pinnacle", "markets": [{"key": "h2h", "outcomes": [
                {"name": home, "price": pin[0]}, {"name": away, "price": pin[1]}]}]}]}


def test_devig_sums_to_one_and_removes_margin():
    probs, book = fair_probs(_game("Cleveland Browns", "Atlanta Falcons"))
    assert book == "pinnacle"
    assert sum(probs.values()) == pytest.approx(1.0)
    # 1/1.6=0.625, 1/2.5=0.4, total 1.025 -> 0.6098
    assert probs["Cleveland Browns"] == pytest.approx(0.625 / 1.025)


def test_match_game_requires_both_teams_and_rejects_ambiguity():
    hint = datetime(2026, 12, 13, 21, tzinfo=timezone.utc)
    markets = [{"yes_sub_title": "Cleveland"}, {"yes_sub_title": "Atlanta"}]
    games = [_game("Cleveland Browns", "Atlanta Falcons"), _game("Chicago Bears", "Miami Dolphins")]
    assert match_game(markets, games, hint)["home_team"] == "Cleveland Browns"
    # same matchup twice (e.g. a doubleheader) -> ambiguous -> no match
    assert match_game(markets, games + [_game("Cleveland Browns", "Atlanta Falcons")], hint) is None
    # wrong day -> no match
    far = [_game("Cleveland Browns", "Atlanta Falcons", t="2026-12-20T18:00:00Z")]
    assert match_game(markets, far, hint) is None
