"""
mosque_painter.py
MMMS - Masjid Mahalla Management System
Author: Gemini
Programmatically draws a mosque silhouette QPixmap asset.
"""

from PyQt6.QtGui import QPixmap, QPainter, QColor, QPainterPath, QBrush, QPen
from PyQt6.QtCore import QRectF, QPointF, Qt

from src.styles.colors import PRIMARY_LIGHT

def draw_mosque_silhouette(width: int, height: int) -> QPixmap:
    """
    Draws a stylized mosque silhouette onto a transparent QPixmap.

    Args:
        width: The desired width of the pixmap.
        height: The desired height of the pixmap.

    Returns:
        A QPixmap containing the mosque silhouette drawing.
    """
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # Set the fill color with transparency
    fill_color = QColor(PRIMARY_LIGHT)
    fill_color.setAlphaF(0.30)
    brush = QBrush(fill_color)
    painter.setBrush(brush)

    # No border for the shapes
    pen = QPen(Qt.GlobalColor.transparent)
    painter.setPen(pen)

    # --- Main Dome ---
    dome_height = height * 0.6
    dome_width = width * 0.5
    dome_x = (width - dome_width) / 2
    dome_y = height - dome_height
    dome_rect = QRectF(dome_x, dome_y, dome_width, dome_height * 2)
    
    path = QPainterPath()
    path.moveTo(dome_x, height)
    path.arcTo(dome_rect, 180, -180)
    path.lineTo(dome_x + dome_width, height)
    path.closeSubpath()
    
    # --- Minarets ---
    minaret_width = width * 0.12
    minaret_height = height * 0.8
    
    # Left Minaret
    left_minaret_x = dome_x - minaret_width * 1.2
    path.addRect(QRectF(left_minaret_x, height - minaret_height, minaret_width, minaret_height))
    
    # Right Minaret
    right_minaret_x = dome_x + dome_width + minaret_width * 0.2
    path.addRect(QRectF(right_minaret_x, height - minaret_height, minaret_width, minaret_height))

    # --- Base ---
    base_height = height * 0.1
    path.addRect(QRectF(0, height - base_height, width, base_height))

    painter.drawPath(path)
    
    # --- Crescent on main dome ---
    crescent_size = dome_width * 0.15
    crescent_x = dome_x + (dome_width / 2) - (crescent_size / 2)
    crescent_y = dome_y - crescent_size * 0.8
    
    crescent_path = QPainterPath()
    crescent_path.addEllipse(QRectF(crescent_x, crescent_y, crescent_size, crescent_size))
    
    # Subtract a smaller ellipse to create the crescent shape
    subtract_ellipse_x = crescent_x + crescent_size * 0.2
    subtract_ellipse_y = crescent_y - crescent_size * 0.1
    crescent_path.addEllipse(QRectF(subtract_ellipse_x, subtract_ellipse_y, crescent_size, crescent_size))

    painter.drawPath(crescent_path)

    painter.end()

    return pixmap
