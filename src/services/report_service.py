"""
report_service.py
MMMS - Utility to generate PDF financial reports.
"""

import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer


class ReportService:
    @staticmethod
    def generate_monthly_pdf(year, output_path):
        """Generates a PDF report for the given fiscal year."""
        from src.controllers.finance_controller import FinanceController
        data = FinanceController.get_monthly_summary(year)
        
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle(
            'TitleStyle', parent=styles['Heading1'], alignment=1,
            fontSize=18, textColor=colors.hexColor('#1e40af'), spaceAfter=20
        )
        elements.append(Paragraph(f"Monthly Financial Report - {year}", title_style))
        elements.append(Spacer(1, 12))

        # Table Header
        table_data = [["Month", "Income", "Expenses", "Net Profit"]]
        
        total_inc = 0
        total_exp = 0
        
        for m in data:
            table_data.append([
                m["month_name"],
                f"Rs. {m['income']:,.2f}",
                f"Rs. {m['expenses']:,.2f}",
                f"Rs. {m['profit']:,.2f}"
            ])
            total_inc += m["income"]
            total_exp += m["expenses"]

        # Footer row
        table_data.append([
            "TOTAL",
            f"Rs. {total_inc:,.2f}",
            f"Rs. {total_exp:,.2f}",
            f"Rs. {total_inc - total_exp:,.2f}"
        ])

        t = Table(table_data, colWidths=[100, 120, 120, 120])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.hexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ]))
        elements.append(t)
        
        # Generation Info
        elements.append(Spacer(1, 40))
        info_style = styles['Italic']
        info_text = f"Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        elements.append(Paragraph(info_text, info_style))

        doc.build(elements)
        return output_path
