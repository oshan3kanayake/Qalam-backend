from src.database.local_db import DatabaseManager
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os
from datetime import datetime

class ReportController:
    @staticmethod
    def generate_individual_attendance_report(student_id: str, start_date: str, end_date: str, output_path: str):
        db = DatabaseManager()
        
        # Fetch Student
        student = db.fetchone("SELECT first_name, last_name FROM students WHERE student_id = ?", (student_id,))
        student_name = f"{student['first_name']} {student['last_name']}" if student else "Unknown Student"
        
        # Fetch Attendance
        records = db.fetchall(
            "SELECT attendance_date, status, check_in_time, notes "
            "FROM attendance_records "
            "WHERE student_id = ? AND attendance_date >= ? AND attendance_date <= ? "
            "ORDER BY attendance_date ASC",
            (student_id, start_date, end_date)
        )
        
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        elements.append(Paragraph(f"6-Month Attendance Report", styles['Title']))
        elements.append(Paragraph(f"Student: {student_name} | From: {start_date} To: {end_date}", styles['Heading2']))
        elements.append(Spacer(1, 12))
        
        # Table
        data = [["Date", "Status", "Check-in Time", "Notes"]]
        present_count = 0
        total_count = len(records)
        
        for r in records:
            data.append([
                r['attendance_date'],
                r['status'],
                r['check_in_time'] or "-",
                r['notes'] or ""
            ])
            if r['status'] == 'Present':
                present_count += 1
                
        table = Table(data, colWidths=[100, 100, 100, 200])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#059669')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 24))
        
        # Summary
        pct = (present_count / total_count * 100) if total_count > 0 else 0
        elements.append(Paragraph(f"<b>Total Days:</b> {total_count}", styles['Normal']))
        elements.append(Paragraph(f"<b>Present:</b> {present_count} ({pct:.1f}%)", styles['Normal']))
        elements.append(Spacer(1, 40))
        
        elements.append(Paragraph("Teacher Signature: _______________________", styles['Normal']))
        
        doc.build(elements)
        return True

    @staticmethod
    def generate_class_attendance_report(class_id: str, start_date: str, end_date: str, output_path: str):
        db = DatabaseManager()
        
        class_rec = db.fetchone("SELECT class_name FROM classes WHERE class_id = ?", (class_id,))
        class_name = class_rec['class_name'] if class_rec else "Unknown Class"
        
        students = db.fetchall("SELECT student_id, first_name, last_name FROM students WHERE class_id = ? ORDER BY first_name", (class_id,))
        records = db.fetchall(
            "SELECT student_id, attendance_date, status "
            "FROM attendance_records "
            "WHERE class_id = ? AND attendance_date >= ? AND attendance_date <= ?",
            (class_id, start_date, end_date)
        )
        
        # Unique dates
        dates = sorted(list(set([r['attendance_date'] for r in records])))
        
        doc = SimpleDocTemplate(output_path, pagesize=landscape(letter))
        elements = []
        styles = getSampleStyleSheet()
        
        elements.append(Paragraph(f"Class Attendance Report: {class_name}", styles['Title']))
        elements.append(Paragraph(f"From: {start_date} To: {end_date}", styles['Heading2']))
        elements.append(Spacer(1, 12))
        
        # Build Matrix
        header = ["Student"] + [d[5:] for d in dates] + ["Total %"]
        data = [header]
        
        total_class_present = 0
        total_class_days = 0
        
        for s in students:
            row = [f"{s['first_name']} {s['last_name']}"]
            s_present = 0
            for d in dates:
                status = "A"
                for r in records:
                    if r['student_id'] == s['student_id'] and r['attendance_date'] == d:
                        if r['status'] == 'Present':
                            status = "P"
                            s_present += 1
                        elif r['status'] == 'Late':
                            status = "L"
                            s_present += 1
                        else:
                            status = "A"
                        break
                row.append(status)
            
            total_class_present += s_present
            total_class_days += len(dates)
            
            pct = (s_present / len(dates) * 100) if dates else 0
            row.append(f"{pct:.1f}%")
            data.append(row)
            
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('FONTSIZE', (0,0), (-1,-1), 8)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 24))
        
        class_pct = (total_class_present / total_class_days * 100) if total_class_days > 0 else 0
        elements.append(Paragraph(f"<b>Class Average Attendance:</b> {class_pct:.1f}%", styles['Normal']))
        
        doc.build(elements)
        return True
