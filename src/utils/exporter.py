"""
exporter.py
Utility class for exporting QTableWidget data to CSV or PDF.
"""
import csv
from datetime import datetime
from PyQt6.QtWidgets import QTableWidget, QLabel
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

class TableExporter:
    @staticmethod
    def _extract_data(table: QTableWidget):
        headers = []
        for i in range(table.columnCount()):
            item = table.horizontalHeaderItem(i)
            headers.append(item.text() if item else f"Column {i+1}")
            
        data = []
        for row in range(table.rowCount()):
            row_data = []
            for col in range(table.columnCount()):
                item = table.item(row, col)
                if item:
                    row_data.append(item.text())
                else:
                    # Sometimes cells have widgets instead of items (e.g. status chips)
                    widget = table.cellWidget(row, col)
                    if widget:
                        labels = widget.findChildren(QLabel)
                        if labels:
                            row_data.append(labels[0].text())
                        else:
                            row_data.append("")
                    else:
                        row_data.append("")
            data.append(row_data)
        return headers, data

    @staticmethod
    def export_to_csv(table: QTableWidget, filepath: str):
        headers, data = TableExporter._extract_data(table)
        with open(filepath, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(data)

    @staticmethod
    def export_to_pdf(table: QTableWidget, title: str, filepath: str):
        headers, data = TableExporter._extract_data(table)
        
        # Use landscape A4 if there are many columns
        page_size = landscape(A4) if len(headers) > 5 else A4
        doc = SimpleDocTemplate(filepath, pagesize=page_size)
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'TitleStyle', parent=styles['Heading1'], alignment=1,
            fontSize=16, textColor=colors.HexColor('#1e40af'), spaceAfter=16
        )
        elements.append(Paragraph(title, title_style))
        elements.append(Spacer(1, 12))

        table_data = [headers] + data
        
        # Calculate roughly equal column widths
        page_width, _ = page_size
        col_width = (page_width - 100) / len(headers) if headers else 100
        
        t = Table(table_data, colWidths=[col_width] * len(headers))
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(t)
        
        elements.append(Spacer(1, 30))
        info_style = styles['Italic']
        info_text = f"Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        elements.append(Paragraph(info_text, info_style))

        doc.build(elements)
