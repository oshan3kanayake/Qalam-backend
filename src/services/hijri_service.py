"""
hijri_service.py
MMMS - Masjid Mahalla Management System
Gregorian to Hijri date conversion and Islamic date tracking.
Uses hijri-converter library with AlAdhan API fallback.
"""

from datetime import date


def gregorian_to_hijri(greg_date=None):
    """Convert Gregorian date to Hijri. Returns (year, month, day, month_name)."""
    if greg_date is None:
        greg_date = date.today()
        
    try:
        from src.controllers.settings_controller import SettingsController
        from datetime import timedelta
        offset_str = SettingsController.get_setting("hijri_offset", "0")
        offset = int(offset_str)
        if offset != 0:
            greg_date = greg_date + timedelta(days=offset)
    except Exception:
        pass
    try:
        from hijri_converter import Hijri, Gregorian
        h = Gregorian(greg_date.year, greg_date.month, greg_date.day).to_hijri()
        month_names = [
            "", "Muharram", "Safar", "Rabi al-Awwal", "Rabi al-Thani",
            "Jumada al-Ula", "Jumada al-Thani", "Rajab", "Sha'ban",
            "Ramadan", "Shawwal", "Dhul Qi'dah", "Dhul Hijjah"
        ]
        return (h.year, h.month, h.day, month_names[h.month] if h.month <= 12 else "")
    except ImportError:
        # Fallback: use AlAdhan API
        try:
            import requests
            url = f"https://api.aladhan.com/v1/gpiToH/{greg_date.strftime('%d-%m-%Y')}"
            resp = requests.get(url, timeout=10)
            data = resp.json().get("data", {}).get("hijri", {})
            return (
                int(data.get("year", 0)),
                int(data.get("month", {}).get("number", 0)),
                int(data.get("day", 0)),
                data.get("month", {}).get("en", "")
            )
        except Exception:
            return (0, 0, 0, "")


def get_hijri_date_string(greg_date=None):
    """Returns a formatted Hijri date string like '10 Ramadan 1447 AH'."""
    y, m, d, name = gregorian_to_hijri(greg_date)
    if y == 0:
        return "Hijri date unavailable"
    return f"{d} {name} {y} AH"


def get_upcoming_islamic_dates():
    """Returns a list of key Islamic dates for the current Hijri year."""
    key_dates = [
        (1, 1, "Islamic New Year"),
        (1, 10, "Day of Ashura"),
        (3, 12, "Mawlid al-Nabi"),
        (7, 27, "Isra & Mi'raj"),
        (8, 15, "Shab-e-Barat"),
        (9, 1, "Ramadan Begins"),
        (10, 1, "Eid al-Fitr"),
        (12, 10, "Eid al-Adha"),
    ]
    try:
        from hijri_converter import Hijri
        today_h = gregorian_to_hijri()
        current_year = today_h[0]
        results = []
        for h_month, h_day, name in key_dates:
            try:
                h = Hijri(current_year, h_month, h_day)
                g = h.to_gregorian()
                
                try:
                    from src.controllers.settings_controller import SettingsController
                    from datetime import timedelta
                    offset = int(SettingsController.get_setting("hijri_offset", "0"))
                    if offset != 0:
                        g = g - timedelta(days=offset)
                except Exception:
                    pass
                    
                results.append({
                    "name": name,
                    "hijri": f"{h_day} {['','Muharram','Safar','Rabi I','Rabi II','Jumada I','Jumada II','Rajab','Shaban','Ramadan','Shawwal','Dhul Qidah','Dhul Hijjah'][h_month]}",
                    "gregorian": g.isoformat(),
                    "passed": g < date.today()
                })
            except Exception:
                continue
        return results
    except ImportError:
        return [{"name": d[2], "hijri": f"{d[1]}/{d[0]}", "gregorian": "", "passed": False}
                for d in key_dates]
