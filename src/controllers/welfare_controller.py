"""
welfare_controller.py
MMMS - Masjid Mahalla Management System
Full CRUD controller for the Welfare (Khidmat) module:
  - Financial Aid Applications
  - Janazah (Funeral) Management
  - Marriage (Nikah) Records
  - Zakat Distribution Log
"""

import uuid
from datetime import date
from src.database.local_db import DatabaseManager


class WelfareController:
    # ── Financial Aid ─────────────────────────────────────────────
    @staticmethod
    def add_aid_application(applicant_name: str, family_id: str, reason: str,
                            amount_requested: float, notes: str = "") -> str:
        if not applicant_name or not applicant_name.strip():
            raise ValueError("Applicant name is required.")
        if not reason or reason == "Select...":
            raise ValueError("Reason/Category is required.")
        if amount_requested <= 0:
            raise ValueError("Amount requested must be greater than zero.")

        from src.utils.security import require_permission
        require_permission("welfare", "create")
        db = DatabaseManager()
        
        family_id = family_id.strip() if family_id else None
        if family_id:
            fam_exists = db.fetchone("SELECT household_id FROM households WHERE household_id = ?", (family_id,))
            if not fam_exists:
                raise ValueError(f"Family ID '{family_id}' does not exist in households database.")

        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        app_id = str(uuid.uuid4())
        try:
            db.execute(
                "INSERT INTO welfare_applications (application_id, branch_id, applicant_name, "
                "family_id, reason, amount_requested, review_notes) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (app_id, branch, applicant_name.strip(), family_id, reason, amount_requested, notes)
            )
            return app_id
        except Exception as e:
            raise RuntimeError(f"Database error saving aid application: {e}")

    @staticmethod
    def update_aid_status(application_id: str, status: str, review_notes: str = "",
                          reviewed_by: str = "", amount_disbursed: float = 0,
                          disbursed_by: str = ""):
        from src.utils.security import require_permission
        require_permission("welfare", "edit")
        db = DatabaseManager()
        
        # Check old status to avoid duplicate transactions
        old_app = db.fetchone("SELECT status, applicant_name, reason FROM welfare_applications WHERE application_id=?", (application_id,))
        
        db.execute(
            "UPDATE welfare_applications SET status=?, review_notes=?, reviewed_by=?, "
            "amount_disbursed=?, disbursed_by=?, updated_at=CURRENT_TIMESTAMP WHERE application_id=?",
            (status, review_notes, reviewed_by, amount_disbursed, disbursed_by, application_id)
        )
        
        # Cross-module integration: create Finance Expense if newly Approved or Disbursed
        if old_app and old_app['status'] not in ('Approved', 'Disbursed') and status in ('Approved', 'Disbursed') and amount_disbursed > 0:
            from src.controllers.finance_controller import FinanceController
            FinanceController.record_transaction(
                txn_type="Outflow",
                category="Welfare Aid",
                amount=amount_disbursed,
                description=f"Welfare Aid: {old_app['reason']} for {old_app['applicant_name']}",
                recorded_by=reviewed_by or disbursed_by
            )

    @staticmethod
    def update_aid_application(application_id: str, applicant_name: str, family_id: str, reason: str,
                               amount_requested: float, notes: str = ""):
        if not applicant_name or not applicant_name.strip():
            raise ValueError("Applicant name is required.")
        if not reason or reason == "Select...":
            raise ValueError("Reason/Category is required.")
        if amount_requested <= 0:
            raise ValueError("Amount requested must be greater than zero.")

        from src.utils.security import require_permission
        require_permission("welfare", "edit")
        db = DatabaseManager()
        family_id = family_id.strip() if family_id else None
        
        db.execute(
            "UPDATE welfare_applications SET applicant_name=?, family_id=?, reason=?, "
            "amount_requested=?, review_notes=?, updated_at=CURRENT_TIMESTAMP WHERE application_id=?",
            (applicant_name.strip(), family_id, reason, amount_requested, notes, application_id)
        )

    @staticmethod
    def get_aid_applications(status_filter: str = None) -> list:
        db = DatabaseManager()
        if status_filter:
            from src.utils.validators import validate_search_query
            # Allow "All" but validate other queries
            status_filter = validate_search_query(status_filter)
            if status_filter != "All":
                return db.fetchall(
                    "SELECT * FROM welfare_applications WHERE status=? ORDER BY application_date DESC",
                    (status_filter,)
                )
        return db.fetchall("SELECT * FROM welfare_applications ORDER BY application_date DESC")

    @staticmethod
    def delete_aid_application(application_id: str):
        from src.utils.security import require_permission
        require_permission("welfare", "delete")
        db = DatabaseManager()
        db.execute("DELETE FROM welfare_applications WHERE application_id = ?", (application_id,))

    # ── Janazah (Funeral) ─────────────────────────────────────────
    @staticmethod
    def add_janazah(deceased_name: str, date_of_death: str, time_of_death: str,
                    age: int, gender: str, family_contact: str,
                    prayer_time: str = "", burial_location: str = "",
                    imam: str = "", notes: str = "") -> str:
        if not deceased_name or not deceased_name.strip():
            raise ValueError("Deceased name is required.")
        if not date_of_death or not date_of_death.strip():
            raise ValueError("Date of death is required.")
        if not gender or gender == "Select...":
            raise ValueError("Gender is required.")
        if not family_contact or not family_contact.strip():
            raise ValueError("Family contact is required.")
        if age < 0:
            raise ValueError("Age cannot be negative.")

        from src.utils.security import require_permission
        require_permission("welfare", "create")
        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        jid = str(uuid.uuid4())
        try:
            db.execute(
                "INSERT INTO janazah_records (janazah_id, branch_id, deceased_name, date_of_death, "
                "time_of_death, age, gender, family_contact, prayer_time, burial_location, imam, notes) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (jid, branch, deceased_name.strip(), date_of_death, time_of_death,
                 age, gender, family_contact.strip(), prayer_time, burial_location, imam, notes)
            )
            return jid
        except Exception as e:
            raise RuntimeError(f"Database error saving janazah record: {e}")

    @staticmethod
    def update_janazah_checklist(janazah_id: str, body_prep: bool,
                                 shrouding: bool, transport: bool):
        from src.utils.security import require_permission
        require_permission("welfare", "edit")
        db = DatabaseManager()
        db.execute(
            "UPDATE janazah_records SET body_prep_done=?, shrouding_done=?, transport_done=? "
            "WHERE janazah_id=?",
            (1 if body_prep else 0, 1 if shrouding else 0, 1 if transport else 0, janazah_id)
        )

    @staticmethod
    def update_janazah(janazah_id: str, deceased_name: str, date_of_death: str, time_of_death: str,
                       age: int, gender: str, family_contact: str,
                       prayer_time: str = "", burial_location: str = "",
                       imam: str = "", notes: str = ""):
        if not deceased_name or not deceased_name.strip():
            raise ValueError("Deceased name is required.")
        if not date_of_death or not date_of_death.strip():
            raise ValueError("Date of death is required.")
        if not gender or gender == "Select...":
            raise ValueError("Gender is required.")
        if not family_contact or not family_contact.strip():
            raise ValueError("Family contact is required.")
        if age < 0:
            raise ValueError("Age cannot be negative.")

        from src.utils.security import require_permission
        require_permission("welfare", "edit")
        db = DatabaseManager()
        db.execute(
            "UPDATE janazah_records SET deceased_name=?, date_of_death=?, time_of_death=?, "
            "age=?, gender=?, family_contact=?, prayer_time=?, burial_location=?, imam=?, notes=?, updated_at=CURRENT_TIMESTAMP "
            "WHERE janazah_id=?",
            (deceased_name.strip(), date_of_death, time_of_death, age, gender,
             family_contact.strip(), prayer_time, burial_location, imam, notes, janazah_id)
        )

    @staticmethod
    def get_janazah_records() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT * FROM janazah_records ORDER BY created_at DESC")

    @staticmethod
    def delete_janazah(janazah_id: str):
        from src.utils.security import require_permission
        require_permission("welfare", "delete")
        db = DatabaseManager()
        db.execute("DELETE FROM janazah_records WHERE janazah_id = ?", (janazah_id,))

    # ── Marriage (Nikah) ──────────────────────────────────────────
    @staticmethod
    def add_marriage(groom_name: str, groom_member_id: str,
                     bride_name: str, bride_member_id: str,
                     marriage_date: str, mahr: str, venue: str,
                     imam_qadi: str, services_provided: str = "",
                     notes: str = "") -> str:
        if not groom_name or not groom_name.strip():
            raise ValueError("Groom name is required.")
        if not bride_name or not bride_name.strip():
            raise ValueError("Bride name is required.")
        if not marriage_date or not marriage_date.strip():
            raise ValueError("Marriage date is required.")
        if not venue or not venue.strip():
            raise ValueError("Venue is required.")

        db = DatabaseManager()

        groom_member_id = groom_member_id.strip() if groom_member_id else None
        if groom_member_id:
            g_exists = db.fetchone("SELECT member_id FROM family_members WHERE member_id = ?", (groom_member_id,))
            if not g_exists:
                raise ValueError(f"Groom Member ID '{groom_member_id}' does not exist in family_members database.")

        bride_member_id = bride_member_id.strip() if bride_member_id else None
        if bride_member_id:
            b_exists = db.fetchone("SELECT member_id FROM family_members WHERE member_id = ?", (bride_member_id,))
            if not b_exists:
                raise ValueError(f"Bride Member ID '{bride_member_id}' does not exist in family_members database.")

        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        mid = str(uuid.uuid4())
        try:
            db.execute(
                "INSERT INTO marriage_records (marriage_id, branch_id, groom_name, groom_member_id, "
                "bride_name, bride_member_id, marriage_date, mahr, venue, imam_qadi, "
                "services_provided, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (mid, branch, groom_name.strip(), groom_member_id,
                 bride_name.strip(), bride_member_id,
                 marriage_date, mahr, venue, imam_qadi, services_provided, notes)
            )
            return mid
        except Exception as e:
            raise RuntimeError(f"Database error saving marriage record: {e}")

    @staticmethod
    def update_marriage(marriage_id: str, groom_name: str, groom_member_id: str,
                        bride_name: str, bride_member_id: str,
                        marriage_date: str, mahr: str, venue: str,
                        imam_qadi: str, services_provided: str = "",
                        notes: str = ""):
        if not groom_name or not groom_name.strip():
            raise ValueError("Groom name is required.")
        if not bride_name or not bride_name.strip():
            raise ValueError("Bride name is required.")
        if not marriage_date or not marriage_date.strip():
            raise ValueError("Marriage date is required.")
        if not venue or not venue.strip():
            raise ValueError("Venue is required.")

        db = DatabaseManager()
        db.execute(
            "UPDATE marriage_records SET groom_name=?, groom_member_id=?, bride_name=?, bride_member_id=?, "
            "marriage_date=?, mahr=?, venue=?, imam_qadi=?, services_provided=?, notes=?, updated_at=CURRENT_TIMESTAMP "
            "WHERE marriage_id=?",
            (groom_name.strip(), groom_member_id.strip() if groom_member_id else None,
             bride_name.strip(), bride_member_id.strip() if bride_member_id else None,
             marriage_date, mahr, venue, imam_qadi, services_provided, notes, marriage_id)
        )

    @staticmethod
    def get_marriages() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT * FROM marriage_records ORDER BY marriage_date DESC")

    @staticmethod
    def delete_marriage(marriage_id: str):
        from src.utils.security import require_permission
        require_permission("welfare", "delete")
        db = DatabaseManager()
        db.execute("DELETE FROM marriage_records WHERE marriage_id = ?", (marriage_id,))

    # ── Zakat Distribution ────────────────────────────────────────
    @staticmethod
    def add_zakat_distribution(recipient_name: str, amount: float,
                               distribution_date: str, category: str,
                               notes: str = "", recorded_by: str = "") -> str:
        if not recipient_name or not recipient_name.strip():
            raise ValueError("Recipient name is required.")
        if amount <= 0:
            raise ValueError("Zakat amount must be greater than zero.")
        if not distribution_date or not distribution_date.strip():
            raise ValueError("Distribution date is required.")
        if not category or category == "Select...":
            raise ValueError("Category is required.")

        db = DatabaseManager()
        branch_row = db.fetchone("SELECT branch_id FROM masjid_branches LIMIT 1")
        branch = branch_row['branch_id'] if branch_row else str(uuid.uuid4())
        did = str(uuid.uuid4())
        try:
            db.execute(
                "INSERT INTO zakat_distributions (distribution_id, branch_id, recipient_name, "
                "amount, distribution_date, category, notes, recorded_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (did, branch, recipient_name.strip(), amount, distribution_date, category, notes, recorded_by)
            )
            return did
        except Exception as e:
            raise RuntimeError(f"Database error saving zakat distribution: {e}")

    @staticmethod
    def update_zakat_distribution(distribution_id: str, recipient_name: str, amount: float,
                                  distribution_date: str, category: str,
                                  notes: str = "", recorded_by: str = ""):
        if not recipient_name or not recipient_name.strip():
            raise ValueError("Recipient name is required.")
        if amount <= 0:
            raise ValueError("Zakat amount must be greater than zero.")
        if not distribution_date or not distribution_date.strip():
            raise ValueError("Distribution date is required.")
        if not category or category == "Select...":
            raise ValueError("Category is required.")

        db = DatabaseManager()
        db.execute(
            "UPDATE zakat_distributions SET recipient_name=?, amount=?, distribution_date=?, "
            "category=?, notes=?, recorded_by=?, updated_at=CURRENT_TIMESTAMP WHERE distribution_id=?",
            (recipient_name.strip(), amount, distribution_date, category, notes, recorded_by, distribution_id)
        )

    @staticmethod
    def get_zakat_distributions() -> list:
        db = DatabaseManager()
        return db.fetchall("SELECT * FROM zakat_distributions ORDER BY distribution_date DESC")

    @staticmethod
    def delete_zakat_distribution(distribution_id: str):
        db = DatabaseManager()
        db.execute("DELETE FROM zakat_distributions WHERE distribution_id = ?", (distribution_id,))

    # ── Dashboard Summary ─────────────────────────────────────────
    @staticmethod
    def get_welfare_summary() -> dict:
        """Summary KPIs for the welfare module."""
        db = DatabaseManager()
        
        aid_row = db.fetchone("SELECT COUNT(*) as c FROM welfare_applications")
        aid_count = aid_row['c'] if aid_row else 0
        
        aid_pending_row = db.fetchone(
            "SELECT COUNT(*) as c FROM welfare_applications WHERE status='Pending'"
        )
        aid_pending = aid_pending_row['c'] if aid_pending_row else 0
        
        janazah_row = db.fetchone("SELECT COUNT(*) as c FROM janazah_records")
        janazah_count = janazah_row['c'] if janazah_row else 0
        
        marriage_row = db.fetchone("SELECT COUNT(*) as c FROM marriage_records")
        marriage_count = marriage_row['c'] if marriage_row else 0
        
        zakat_row = db.fetchone(
            "SELECT COALESCE(SUM(amount), 0) as t FROM zakat_distributions"
        )
        zakat_total = zakat_row['t'] if zakat_row else 0

        return {
            "aid_applications": aid_count,
            "aid_pending": aid_pending,
            "janazah_records": janazah_count,
            "marriages": marriage_count,
            "zakat_distributed": zakat_total,
        }
