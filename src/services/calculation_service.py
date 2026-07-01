"""
calculation_service.py
MMMS - Masjid Mahalla Management System
Calculates Zakat obligations based on Assets and Liabilities.
"""

from src.database.local_db import DatabaseManager

class ZakatCalculator:
    @staticmethod
    def get_financial_summary() -> dict:
        """Fetch total assets and total liabilities from the database."""
        db = DatabaseManager()
        
        # Total Assets
        asset_row = db.fetchone("SELECT COALESCE(SUM(current_value), 0) as total FROM assets")
        total_assets = asset_row['total'] if asset_row and asset_row['total'] else 0
        
        # Total Liabilities
        liability_row = db.fetchone("SELECT COALESCE(SUM(amount_owed), 0) as total FROM liabilities")
        total_liabilities = liability_row['total'] if liability_row and liability_row['total'] else 0
        
        net_wealth = total_assets - total_liabilities
        return {
            'total_assets': total_assets,
            'total_liabilities': total_liabilities,
            'net_wealth': net_wealth
        }

    @staticmethod
    def calculate_zakat(nisab_threshold: float) -> dict:
        """Calculate Zakat based on Net Wealth and Nisab threshold."""
        summary = ZakatCalculator.get_financial_summary()
        net_wealth = summary['net_wealth']
        
        is_eligible = net_wealth >= nisab_threshold
        zakat_amount = net_wealth * 0.025 if is_eligible else 0
        
        summary['nisab_threshold'] = nisab_threshold
        summary['is_eligible'] = is_eligible
        summary['zakat_amount'] = zakat_amount
        return summary
