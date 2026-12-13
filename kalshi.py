"""Minimal Kalshi REST client: public market data plus signed portfolio calls."""
import base64
import os
import re
import time
import uuid

import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import config

API_PREFIX = "/trade-api/v2"


class KalshiError(Exception):
    pass


_UUID = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")


def clean_key_id(raw: str) -> str | None:
    """Kalshi key IDs are UUIDs. Pull one out of whatever was pasted (labels, extra lines);
    otherwise fall back to the first non-empty line."""
    m = _UUID.search(raw)
    if m:
        return m.group(0)
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    return lines[0] if lines else None


def f_or(x, default: float) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


class Kalshi:
    def __init__(self, key_id: str | None = None, private_key_pem: str | None = None):
        self.s = requests.Session()
        self.key_id = key_id
        self.key = None
        if private_key_pem:
            self.key = serialization.load_pem_private_key(private_key_pem.encode(), password=None)
        self._last = 0.0

    @classmethod
    def from_env(cls) -> "Kalshi":
        # Trim stray spaces/newlines that sneak in when pasting secrets.
        key_id = clean_key_id(os.environ.get("KALSHI_KEY_ID") or "")
        pem = (os.environ.get("KALSHI_PRIVATE_KEY") or "").strip() or None
        return cls(key_id, pem)

    @property
    def authed(self) -> bool:
        return bool(self.key_id and self.key)

    # --- signing (same scheme as Kalshi's official SDK) ----------------------
    def _sign(self, method: str, path: str) -> dict:
        ts = str(int(time.time() * 1000))
        msg = (ts + method.upper() + API_PREFIX + path.split("?")[0]).encode()
        if isinstance(self.key, Ed25519PrivateKey):
            sig = self.key.sign(msg)
        else:
            sig = self.key.sign(
                msg,
                padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
                hashes.SHA256(),
            )
        return {
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-SIGNATURE": base64.b64encode(sig).decode(),
            "KALSHI-ACCESS-TIMESTAMP": ts,
        }

    def _req(self, method: str, path: str, params=None, body=None, auth=False):
        if auth and not self.authed:
            raise KalshiError("API key missing: set KALSHI_KEY_ID and KALSHI_PRIVATE_KEY secrets")
        for attempt in range(6):
            wait = config.KALSHI_MIN_INTERVAL - (time.time() - self._last)   # pace calls
            if wait > 0:
                time.sleep(wait)
            # Signed requests count against your account's rate limit instead of a shared IP.
            headers = self._sign(method, path) if (auth or self.authed) else {}
            self._last = time.time()
            r = self.s.request(method, config.KALSHI_BASE + path, params=params, json=body,
                               headers=headers, timeout=20)
            if r.status_code == 429 or r.status_code >= 500:
                retry_after = f_or(r.headers.get("Retry-After"), 0)
                time.sleep(max(retry_after, 2 + 2 ** attempt))
                continue
            if r.status_code >= 400:
                raise KalshiError(f"{method} {path} -> {r.status_code}: {r.text[:300]}")
            return r.json()
        raise KalshiError(f"{method} {path} failed after retries")

    # --- public --------------------------------------------------------------
    def weather_series(self) -> list[dict]:
        d = self._req("GET", "/series", params={"category": "Climate and Weather", "tags": "Daily temperature"})
        return d.get("series") or []

    def open_events(self, series_ticker: str) -> list[dict]:
        d = self._req("GET", "/events", params={"series_ticker": series_ticker, "status": "open",
                                                 "with_nested_markets": "true"})
        return d.get("events") or []

    def market(self, ticker: str) -> dict:
        return self._req("GET", f"/markets/{ticker}")["market"]

    def event(self, event_ticker: str) -> dict:
        return self._req("GET", f"/events/{event_ticker}")

    # --- portfolio (signed) --------------------------------------------------
    def balance(self) -> dict:
        return self._req("GET", "/portfolio/balance", auth=True)

    def positions(self) -> list[dict]:
        out, cursor = [], None
        while True:
            params = {"limit": 100, "count_filter": "position"}
            if cursor:
                params["cursor"] = cursor
            d = self._req("GET", "/portfolio/positions", params=params, auth=True)
            out += d.get("market_positions") or []
            cursor = d.get("cursor")
            if not cursor:
                return out

    def buy(self, ticker: str, side: str, count: int, price: float) -> dict:
        """Immediate-or-cancel buy. V2 orders quote the YES leg only:
        buying YES = bid at the YES price; buying NO = ask (sell YES) at 1 - NO price."""
        if side == "yes":
            book_side, yes_px = "bid", price
        else:
            book_side, yes_px = "ask", 1.0 - price
        body = {
            "ticker": ticker,
            "client_order_id": f"wxbot-{uuid.uuid4().hex[:20]}",
            "side": book_side,
            "count": f"{count}",
            "price": f"{yes_px:.2f}",
            "time_in_force": "immediate_or_cancel",
            "self_trade_prevention_type": "taker_at_cross",
        }
        return self._req("POST", "/portfolio/events/orders", body=body, auth=True)
