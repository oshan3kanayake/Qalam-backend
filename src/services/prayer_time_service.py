"""
prayer_time_service.py
MMMS - Masjid Mahalla Management System
Fetches daily prayer times from AlAdhan API with SQLite caching.
Default: Method 5 (Karachi), Colombo Sri Lanka.
"""

import uuid
from datetime import date, datetime

DEFAULT_LAT = 6.9271
DEFAULT_LNG = 79.8612
DEFAULT_METHOD = 5


def fetch_prayer_times(target_date=None, lat=DEFAULT_LAT, lng=DEFAULT_LNG, method=DEFAULT_METHOD):
    if target_date is None:
        target_date = date.today()
    try:
        import requests
        url = (f"https://api.aladhan.com/v1/timings/"
               f"{target_date.strftime('%d-%m-%Y')}"
               f"?latitude={lat}&longitude={lng}&method={method}")
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        timings = resp.json().get("data", {}).get("timings", {})
        return {
            "fajr": timings.get("Fajr", ""),
            "sunrise": timings.get("Sunrise", ""),
            "dhuhr": timings.get("Dhuhr", ""),
            "asr": timings.get("Asr", ""),
            "maghrib": timings.get("Maghrib", ""),
            "isha": timings.get("Isha", ""),
        }
    except Exception:
        return None


def get_prayer_times(target_date=None):
    from src.database.local_db import DatabaseManager
    from src.controllers.settings_controller import SettingsController
    if target_date is None:
        target_date = date.today()
    date_str = target_date.isoformat()
    db = DatabaseManager()
    
    # Retrieve assigned location coordinates and calculation method from settings
    lat_val = SettingsController.get_setting("latitude", str(DEFAULT_LAT))
    lng_val = SettingsController.get_setting("longitude", str(DEFAULT_LNG))
    method_val = SettingsController.get_setting("calculation_method", str(DEFAULT_METHOD))

    try:
        lat = float(lat_val)
    except ValueError:
        lat = DEFAULT_LAT
    try:
        lng = float(lng_val)
    except ValueError:
        lng = DEFAULT_LNG
    try:
        method = int(method_val)
    except ValueError:
        method = DEFAULT_METHOD

    cached = db.fetchone("SELECT * FROM prayer_time_cache WHERE date = ?", (date_str,))
    if cached:
        return {"fajr": cached["fajr"], "sunrise": cached["sunrise"],
                "dhuhr": cached["dhuhr"], "asr": cached["asr"],
                "maghrib": cached["maghrib"], "isha": cached["isha"],
                "date": date_str, "source": "cache"}
    times = fetch_prayer_times(target_date, lat=lat, lng=lng, method=method)
    if times:
        cache_id = str(uuid.uuid4())
        db.execute(
            "INSERT OR REPLACE INTO prayer_time_cache "
            "(cache_id, date, fajr, sunrise, dhuhr, asr, maghrib, isha) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (cache_id, date_str, times["fajr"], times["sunrise"],
             times["dhuhr"], times["asr"], times["maghrib"], times["isha"]))
        times["date"] = date_str
        times["source"] = "api"
        return times
    return {"fajr": "--:--", "sunrise": "--:--", "dhuhr": "--:--",
            "asr": "--:--", "maghrib": "--:--", "isha": "--:--",
            "date": date_str, "source": "offline"}


def get_next_prayer(times):
    if not times:
        return ("Fajr", "--:--")
    now = datetime.now().strftime("%H:%M")
    order = [("Fajr","fajr"),("Sunrise","sunrise"),("Dhuhr","dhuhr"),
             ("Asr","asr"),("Maghrib","maghrib"),("Isha","isha")]
    for name, key in order:
        t = times.get(key, "")
        if t and t > now:
            return (name, t)
    return ("Fajr", times.get("fajr", "--:--"))
