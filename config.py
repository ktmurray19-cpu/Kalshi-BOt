"""Every number the bot trades on. Change these, not the code."""
import os
from datetime import datetime

# --- Mode -------------------------------------------------------------------
# Real orders only when the GitHub repository variable LIVE_TRADING is "true".
LIVE = os.environ.get("LIVE_TRADING", "").strip().lower() == "true"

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

# --- Plumbing ---------------------------------------------------------------
KALSHI_BASE = "https://api.elections.kalshi.com/trade-api/v2"
NWS_BASE = "https://api.weather.gov"
USER_AGENT = "kalshi-weather-bot/0.1"
KALSHI_MIN_INTERVAL = 0.6   # seconds between Kalshi calls; their public limit is easy to trip
