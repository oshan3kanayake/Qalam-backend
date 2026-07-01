"""
prayer_time_controller.py
MMMS - Masjid Mahalla Management System
Controller for prayer times and Hijri calendar data.
"""

from datetime import date
from src.services.prayer_time_service import get_prayer_times, get_next_prayer
from src.services.hijri_service import get_hijri_date_string, get_upcoming_islamic_dates


class PrayerTimeController:
    @staticmethod
    def get_today_times():
        return get_prayer_times(date.today())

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
