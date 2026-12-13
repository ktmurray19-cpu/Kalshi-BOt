"""National Weather Service data: forecast high and the high observed so far today.

Kalshi settles on the official daily climate report for a station, measured over
the local-standard-time day (midnight to midnight LST, so 1am-1am during DST).
"""
import re
import time
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

import config


class NWS:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": config.USER_AGENT, "Accept": "application/geo+json"})
        self._station = {}
        self._fc = {}

    def _get(self, url: str, params=None) -> dict:
        for attempt in range(4):
            r = self.s.get(url, params=params, timeout=20)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 404:
                raise LookupError(url)
            time.sleep(1.5 * (attempt + 1))   # NWS throws transient 5xx often
        r.raise_for_status()
        return r.json()

    def station(self, sid: str) -> dict:
        if sid not in self._station:
            st = self._get(f"{config.NWS_BASE}/stations/{sid}")
            lon, lat = st["geometry"]["coordinates"][:2]
            pt = self._get(f"{config.NWS_BASE}/points/{lat:.4f},{lon:.4f}")["properties"]
            self._station[sid] = {
                "tz": ZoneInfo(st["properties"]["timeZone"]),
                "forecast": pt["forecast"],
                "hourly": pt["forecastHourly"],
            }
        return self._station[sid]

    def _periods(self, url: str) -> list[dict]:
        if url not in self._fc:
            self._fc[url] = self._get(url)["properties"]["periods"]
        return self._fc[url]

    def forecast_high(self, sid: str, day: date, now: datetime) -> float | None:
        """Best forecast of the day's max (deg F): the daytime-period high and the
        max of the remaining hourly forecast, whichever is larger."""
        st = self.station(sid)
        start, end = climate_day(day, st["tz"])
        cands = []
        for p in self._periods(st["forecast"]):
            t = datetime.fromisoformat(p["startTime"])
            if p["isDaytime"] and t.astimezone(st["tz"]).date() == day and p["temperatureUnit"] == "F":
                cands.append(float(p["temperature"]))
        hourly = [float(p["temperature"]) for p in self._periods(st["hourly"])
                  if start <= datetime.fromisoformat(p["startTime"]) < end
                  and datetime.fromisoformat(p["startTime"]) >= now - timedelta(hours=1)
                  and p["temperatureUnit"] == "F"]
        if hourly:
            cands.append(max(hourly))
        return max(cands) if cands else None

    def observed_max(self, sid: str, day: date, now: datetime) -> float | None:
        """Highest reading so far in the climate day (deg F), or None."""
        st = self.station(sid)
        start, end = climate_day(day, st["tz"])
        if now < start:
            return None
        d = self._get(f"{config.NWS_BASE}/stations/{sid}/observations",
                      params={"start": start.isoformat().replace("+00:00", "Z")})
        temps = []
        for f in d.get("features", []):
            p = f["properties"]
            ts = datetime.fromisoformat(p["timestamp"])
            v = (p.get("temperature") or {}).get("value")
            if v is None or not (start <= ts < end):
                continue
            if (p["temperature"].get("qualityControl") or "V") in ("X", "Q"):
                continue
            temps.append(v * 9 / 5 + 32)
        return max(temps) if temps else None


def climate_day(day: date, tz: ZoneInfo) -> tuple[datetime, datetime]:
    """UTC start/end of the local-standard-time day."""
    std = tz.utcoffset(datetime(day.year, 1, 15))
    std_tz = timezone(std)
    start = datetime(day.year, day.month, day.day, tzinfo=std_tz).astimezone(timezone.utc)
    return start, start + timedelta(days=1)


_MONTHS = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def event_date(event_ticker: str) -> date | None:
    m = re.search(r"-(\d{2})([A-Z]{3})(\d{2})$", event_ticker)
    if not m or m.group(2) not in _MONTHS:
        return None
    return date(2000 + int(m.group(1)), _MONTHS[m.group(2)], int(m.group(3)))


def station_id(rules_primary: str) -> str | None:
    """'... recorded at New York City (CLINYC) ...' -> 'KNYC'."""
    m = re.search(r"\(CLI([A-Z]{3})\)", rules_primary or "")
    return "K" + m.group(1) if m else None
