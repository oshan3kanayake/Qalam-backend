"""
finance_controller.py
MMMS - Masjid Mahalla Management System
Full CRUD controller for the Finance module:
  - Donations (enhanced with types)
  - Income & Expenses (category-based)
  - Monthly summary view
  - Assets & Liabilities
"""

import uuid
from datetime import date, datetime
from src.database.local_db import DatabaseManager


class FinanceController:
    # ── Dashboard ─────────────────────────────────────────────────
    @staticmethod
    def get_dashboard_data() -> dict:
        """Fetches live KPI metrics and latest transactions from the SQLite db."""
        db = DatabaseManager()

        don_row = db.fetchone(
            "SELECT COALESCE(SUM(amount), 0) as t FROM donations"
        )
        donations_total = don_row['t'] if don_row else 0

        exp_row = db.fetchone(
            "SELECT COALESCE(SUM(amount), 0) as t FROM financial_transactions WHERE transaction_type='Outflow'"
        )
        expenses_total = exp_row['t'] if exp_row else 0

        zak_row = db.fetchone(
            "SELECT COALESCE(SUM(amount), 0) as t FROM donations WHERE donation_type IN ('Zakat', 'Zakat al-Fitr', 'Zakat al-Maal')"
        )
        zakat_total = zak_row['t'] if zak_row else 0

        ytd_total = donations_total - expenses_total

        kpis = [
            ("Total In (YTD)", f"Rs. {ytd_total:,.0f}"),
            ("Donations", f"Rs. {donations_total:,.0f}"),
            ("Expenses", f"Rs. {expenses_total:,.0f}"),
            ("Zakat Collected", f"Rs. {zakat_total:,.0f}")
        ]

        # Fetch donations
        donations_raw = db.fetchall(
            "SELECT transaction_date, donation_type, donor_name, donation_id, amount, status "
            "FROM donations ORDER BY transaction_date DESC LIMIT 50"
        )
        donations = [
            (
                r['transaction_date'].split()[0] if r['transaction_date'] else '',
                f"{r.get('donation_type', 'Sadaqah')} — {r.get('donor_name', 'Anonymous')}",
                r['donation_id'][:8],
                f"{r['amount']:,.0f}",
                r['status'].capitalize(),
                "#10b981"
            )
            for r in donations_raw
        ]

        # Fetch expenses
        expenses_raw = db.fetchall(
            "SELECT transaction_date, description, transaction_id, amount, 'Paid' as s "
            "FROM financial_transactions WHERE transaction_type='Outflow' ORDER BY transaction_date DESC LIMIT 50"
        )
        expenses = [
            (
                r['transaction_date'].split()[0] if r['transaction_date'] else '',
                r['description'] or '',
                r['transaction_id'][:8],
                f"{r['amount']:,.0f}",
                r['s'],
                "#ef4444"
            )
            for r in expenses_raw
        ]

        # Fetch zakat distributions
        zakat_raw = db.fetchall(
            "SELECT distribution_date, recipient_name, distribution_id, amount, category "
            "FROM zakat_distributions ORDER BY distribution_date DESC LIMIT 50"
        )
        zakat = [
            (
                r['distribution_date'] or '',
                f"{r['recipient_name']} — {r.get('category', '')}",
                r['distribution_id'][:8],
                f"{r['amount']:,.0f}",
                "Distributed",
                "#10b981"
            )
            for r in zakat_raw
        ]

        return {
            "kpis": kpis,
            "donations": donations,
            "expenses": expenses,
            "zakat": zakat
        }

    @staticmethod
    def get_expense_dashboard_data() -> dict:
        """Fetches detailed expense data for the Expense Management Dashboard."""
        db = DatabaseManager()

        # Total Expenses
        exp_row = db.fetchone(
            "SELECT COALESCE(SUM(amount), 0) as t FROM financial_transactions WHERE transaction_type='Outflow'"
        )
        total_expenses = exp_row['t'] if exp_row else 0

        # Group by Category for KPIs
        cats_raw = db.fetchall(
            "SELECT category, SUM(amount) as t FROM financial_transactions "
            "WHERE transaction_type='Outflow' GROUP BY category"
        )
        
        category_totals = {r['category']: r['t'] for r in cats_raw}
        
        utilities = category_totals.get('Utilities', 0) + category_totals.get('Utility Bills', 0)
        salaries = category_totals.get('Salaries', 0) + category_totals.get('Salary', 0)
        maintenance = category_totals.get('Maintenance', 0) + category_totals.get('Repairs', 0)

        kpis = [
            ("Total Expenses", f"Rs. {total_expenses:,.0f}"),
            ("Utility Bills", f"Rs. {utilities:,.0f}"),
            ("Salaries", f"Rs. {salaries:,.0f}"),
            ("Maintenance", f"Rs. {maintenance:,.0f}")
        ]

        # Fetch recent expenses
        expenses_raw = db.fetchall(
            "SELECT transaction_date, category, description, transaction_id, amount, 'Paid' as s "
            "FROM financial_transactions WHERE transaction_type='Outflow' ORDER BY transaction_date DESC"
        )
        expenses = [
            (
                r['transaction_date'].split()[0] if r['transaction_date'] else '',
                r['category'] or 'General',
                r['description'] or '',
                r['transaction_id'][:8],
                f"{r['amount']:,.0f}",
                r['s'],
                "#ef4444"
            )
            for r in expenses_raw
        ]

        return {
            "kpis": kpis,
            "category_totals": category_totals,
            "expenses": expenses
        }

    # ── Donations ─────────────────────────────────────────────────
    @staticmethod
    def record_donation(donation_type: str, donor_name: str, amount: float,
                        method: str, notes: str = "", family_id: str = None):
        """Record a new donation with full detail."""
        from src.utils.security import require_permission
        require_permission("finance", "create")
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        txn_id = str(uuid.uuid4())
        donor = donor_name.strip() if donor_name.strip() else "Anonymous"
        
        family_id = family_id.strip() if family_id else None
        if family_id:
            fam_exists = db.fetchone("SELECT household_id FROM households WHERE household_id = ?", (family_id,))
            if not fam_exists:
                raise ValueError(f"Family ID '{family_id}' does not exist in households database.")

        db.execute(
            "INSERT INTO donations (donation_id, branch_id, amount, payment_method, "
            "donation_type, donor_name, notes, family_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (txn_id, branch, amount, method, donation_type, donor, notes, family_id)
        )
        return txn_id

    @staticmethod
    def get_donations(limit: int = 100) -> list:
        db = DatabaseManager()
        return db.fetchall(
            "SELECT * FROM donations ORDER BY transaction_date DESC LIMIT ?", (limit,)
        )

    # ── Income & Expenses ─────────────────────────────────────────
    @staticmethod
    def record_transaction(txn_type: str, category: str, amount: float,
                           description: str = "", recorded_by: str = ""):
        """Record an income or expense transaction."""
        from src.utils.security import require_permission
        require_permission("finance", "create")
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        txn_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO financial_transactions (transaction_id, branch_id, transaction_type, "
            "category, amount, description, recorded_by) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (txn_id, branch, txn_type, category, amount, description, recorded_by)
        )
        return txn_id

    # ── Categories ────────────────────────────────────────────────
    @staticmethod
    def get_categories(category_type: str = None) -> list:
        db = DatabaseManager()
        if category_type:
            return db.fetchall(
                "SELECT * FROM finance_categories WHERE category_type = ? ORDER BY name",
                (category_type,)
            )
        return db.fetchall("SELECT * FROM finance_categories ORDER BY category_type, name")

    @staticmethod
    def add_category(name: str, category_type: str, is_recurring: bool = False):
        from src.utils.security import require_permission
        require_permission("finance", "create")
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        cat_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO finance_categories (category_id, branch_id, name, category_type, is_recurring) "
            "VALUES (?, ?, ?, ?, ?)",
            (cat_id, branch, name, category_type, 1 if is_recurring else 0)
        )
        return cat_id

    # ── Monthly Summary ───────────────────────────────────────────
    @staticmethod
    def get_monthly_summary(year: int = None) -> list:
        """
        Returns 12-month breakdown: [{ month, month_name, income, expenses, profit }, ...]
        """
        if year is None:
            year = date.today().year

        db = DatabaseManager()
        months = []
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        for m in range(1, 13):
            start = f"{year}-{m:02d}-01"
            if m < 12:
                end = f"{year}-{m + 1:02d}-01"
            else:
                end = f"{year + 1}-01-01"

            # Income = donations in this month
            income_row = db.fetchone(
                "SELECT COALESCE(SUM(amount), 0) as t FROM donations "
                "WHERE transaction_date >= ? AND transaction_date < ?",
                (start, end)
            )
            # Also add Inflow transactions
            inflow_row = db.fetchone(
                "SELECT COALESCE(SUM(amount), 0) as t FROM financial_transactions "
                "WHERE transaction_type='Inflow' AND transaction_date >= ? AND transaction_date < ?",
                (start, end)
            )
            income_val = income_row['t'] if (income_row and income_row['t'] is not None) else 0
            inflow_val = inflow_row['t'] if (inflow_row and inflow_row['t'] is not None) else 0
            income = income_val + inflow_val

            # Expenses
            expense_row = db.fetchone(
                "SELECT COALESCE(SUM(amount), 0) as t FROM financial_transactions "
                "WHERE transaction_type='Outflow' AND transaction_date >= ? AND transaction_date < ?",
                (start, end)
            )
            expenses = expense_row['t'] if (expense_row and expense_row['t'] is not None) else 0

            months.append({
                "month": m,
                "month_name": month_names[m - 1],
                "income": income,
                "expenses": expenses,
                "profit": income - expenses
            })

        return months

    # ── Assets ────────────────────────────────────────────────────
    @staticmethod
    def add_asset(name: str, category: str, purchase_date: str,
                  purchase_price: float, current_value: float, notes: str = ""):
        from src.utils.security import require_permission
        require_permission("finance", "create")
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        asset_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO assets (asset_id, branch_id, asset_name, category, "
            "purchase_date, purchase_price, current_value, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (asset_id, branch, name, category, purchase_date, purchase_price, current_value, notes)
        )
        return asset_id

    @staticmethod
    def get_assets() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT * FROM assets ORDER BY created_at DESC")

    @staticmethod
    def delete_asset(asset_id: str):
        from src.utils.security import require_permission
        require_permission("finance", "delete")
        db = DatabaseManager()
        db.execute("DELETE FROM assets WHERE asset_id = ?", (asset_id,))

    # ── Liabilities ───────────────────────────────────────────────
    @staticmethod
    def add_liability(name: str, creditor: str, amount_owed: float,
                      monthly_payment: float, due_date: str, notes: str = ""):
        from src.utils.security import require_permission
        require_permission("finance", "create")
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        lid = str(uuid.uuid4())
        db.execute(
            "INSERT INTO liabilities (liability_id, branch_id, liability_name, creditor, "
            "amount_owed, monthly_payment, due_date, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (lid, branch, name, creditor, amount_owed, monthly_payment, due_date, notes)
        )
        return lid

    @staticmethod
    def get_liabilities() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT * FROM liabilities ORDER BY due_date ASC")

    @staticmethod
    def delete_liability(liability_id: str):
        from src.utils.security import require_permission
        require_permission("finance", "delete")
        db = DatabaseManager()
        db.execute("DELETE FROM liabilities WHERE liability_id = ?", (liability_id,))
