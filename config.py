"""Every number the bot trades on. Change these, not the code."""
import os
from datetime import datetime

# --- Mode -------------------------------------------------------------------
# Real orders only when the GitHub repository variable LIVE_TRADING is "true".
LIVE = os.environ.get("LIVE_TRADING", "").strip().lower() == "true"
# Paused: settle, log and learn as usual, but place no new orders. Would-be trades go to
# state/shadow_trades.csv so they can still be scored. Set by evidence, not by mood:
# Oct-Dec backtest showed the bot's typical bet (NO on favored brackets at 20-50c) losing 12-28%.
PAUSED = os.environ.get("PAUSED", "true").strip().lower() == "true"

# Stop opening new positions after this time (UTC, ISO format); open ones still settle.
# Set by the repository variable SPRINT_END_UTC, e.g. 2026-12-15T18:00:00Z. Empty = no end.
_end = os.environ.get("SPRINT_END_UTC", "").strip()
SPRINT_END = datetime.fromisoformat(_end.replace("Z", "+00:00")) if _end else None

# --- Money rules ------------------------------------------------------------
START_BANKROLL = 20.00      # the bot only ever counts $20, whatever the account holds
HALT_EQUITY = 10.00         # stop trading for good if the bot's equity falls below this
MAX_PER_EVENT = 4.00        # max dollars in any one city/day
MAX_EXPOSURE_FRAC = 0.50    # max share of equity tied up in open positions
KELLY_FRACTION = 0.25       # quarter Kelly
MIN_EDGE = 0.05             # need >= 5 cents of edge per contract after fees
MODEL_WEIGHT = 0.5          # trade on 50% model + 50% market price until the model is proven
MAX_EDGE = 0.30             # a bigger "edge" on a liquid market is treated as a model error
PRICE_MIN, PRICE_MAX = 0.05, 0.95   # skip longshots and near-certainties
FEE_RATE = 0.07             # Kalshi quadratic fee: 0.07 * C * P * (1 - P)

# --- Which markets ----------------------------------------------------------
MIN_HOURS_TO_CLOSE = 0.5
MAX_HOURS_TO_CLOSE = 36.0
MAX_MODEL_MARKET_GAP = 5.0  # skip a city/day if model and market disagree by > 5 deg F

# --- Weather model ----------------------------------------------------------
# sigma (deg F) = BASE + PER_HOUR * hours left in the climate day, clamped.
# These are starting guesses; the daily review calibrates them.
SIGMA_BASE = 1.5
SIGMA_PER_HOUR = 0.05
SIGMA_MIN, SIGMA_MAX = 1.2, 4.5
OBS_BUMP = 1.0              # true daily max tends to beat the hourly readings by ~1 deg

# --- Sports (practice mode only: never places real orders) -----------------
# Kalshi game series -> The Odds API sport key.
SPORTS = {
    "KXNFLGAME": "americanfootball_nfl",
    "KXNBAGAME": "basketball_nba",
    "KXNHLGAME": "icehockey_nhl",
    "KXNCAAMBGAME": "basketball_ncaab",
}
ODDS_BOOKMAKERS = "pinnacle,betfair_ex_eu"   # sharp books; one request = 1 credit per sport
ODDS_FETCH_HOURS_UTC = (15, 21, 0)           # 10am, 4pm, 7pm ET: ~360 credits/month of the free 500
SPORTS_MIN_EDGE = 0.03                       # cents of edge per contract after fees
SPORTS_MAX_GAP = 0.15                        # bigger gap than this = probably a team mismatch, skip

# --- Plumbing ---------------------------------------------------------------
KALSHI_BASE = "https://api.elections.kalshi.com/trade-api/v2"
NWS_BASE = "https://api.weather.gov"
ODDS_BASE = "https://api.the-odds-api.com/v4"
USER_AGENT = "kalshi-weather-bot/0.1"
KALSHI_MIN_INTERVAL = float(os.environ.get("KALSHI_MIN_INTERVAL", "0.6"))   # seconds between Kalshi calls; their public limit is easy to trip
