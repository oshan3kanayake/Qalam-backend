"""prayer_time_controller.py — Controller for prayer times and Hijri calendar data."""
import uuid
from datetime import date
from src.services.prayer_time_service import get_prayer_times, get_next_prayer
from src.services.hijri_service import get_hijri_date_string, get_upcoming_islamic_dates


class PrayerTimeController:
    @staticmethod
    def get_today_times():
        return get_prayer_times(date.today())

    @staticmethod
    def update_times(data: dict) -> dict:
        """
        Manually save/override prayer times for a given date (defaults to today).
        Upserts into prayer_time_cache so times survive restarts and take precedence
        over the AlAdhan API for that date.
        """
        from src.database.local_db import DatabaseManager
        db = DatabaseManager()
        date_str = (data.get("date") or date.today().isoformat()).strip()
        prayer_keys = ["fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"]
        existing = db.fetchone("SELECT * FROM prayer_time_cache WHERE date = ?", (date_str,))
        values = {}
        for key in prayer_keys:
            if key in data and data.get(key) is not None:
                values[key] = str(data.get(key)).strip()
            elif existing:
                values[key] = existing.get(key)
            else:
                values[key] = ""
        cache_id = existing["cache_id"] if existing else str(uuid.uuid4())
        db.execute(
            "INSERT OR REPLACE INTO prayer_time_cache "
            "(cache_id, date, fajr, sunrise, dhuhr, asr, maghrib, isha) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (cache_id, date_str, values["fajr"], values["sunrise"],
             values["dhuhr"], values["asr"], values["maghrib"], values["isha"])
        )
        result = dict(values)
        result["date"] = date_str
        result["source"] = "manual"
        return result

    @staticmethod
    def get_times_for_date(target_date):
        return get_prayer_times(target_date)

    @staticmethod
    def get_next_prayer_info():
        times = get_prayer_times(date.today())
        name, time_str = get_next_prayer(times)
        return {"name": name, "time": time_str}

    @staticmethod
    def get_hijri_date(greg_date=None):
        return get_hijri_date_string(greg_date)

    @staticmethod
    def get_upcoming_dates():
        return get_upcoming_islamic_dates()
