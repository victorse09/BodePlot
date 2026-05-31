import math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen, QFont
from PyQt6.QtCore import Qt, pyqtSignal, QRectF

class DialWidget(QWidget):
    valueChanged = pyqtSignal(float)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(100, 100)
        self._value = 0.0
        self._min = 0.0
        self._max = 100.0
        self._angle = 225  # Starting angle (bottom left)
        self._dragging = False
        self._last_y = 0
        
    def setValue(self, value):
        self._value = max(self._min, min(self._max, value))
        # Map value to angle 225 to -45
        span = 270
        ratio = (self._value - self._min) / (self._max - self._min) if self._max > self._min else 0
        self._angle = 225 - (ratio * span)
        self.update()
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._last_y = event.position().y()
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False
            
    def mouseMoveEvent(self, event):
        if self._dragging:
            dy = event.position().y() - self._last_y
            self._last_y = event.position().y()
            
            # Change value based on vertical mouse movement
            range_val = self._max - self._min
            delta = -dy * (range_val / 200.0)  # Sensitivity
            
            new_val = self._value + delta
            self.setValue(new_val)
            self.valueChanged.emit(self._value)
            
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        size = min(rect.width(), rect.height()) - 10
        x = (rect.width() - size) / 2
        y = (rect.height() - size) / 2
        
        # Draw background circle
        painter.setPen(QPen(QColor('#2a2a4a'), 4))
        painter.setBrush(QColor('#0f3460'))
        painter.drawEllipse(int(x), int(y), int(size), int(size))
        
        # Draw active arc
        painter.setPen(QPen(QColor('#00d2ff'), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        start_angle = 225 * 16
        span_angle = (self._angle - 225) * 16
        painter.drawArc(QRectF(x, y, size, size), int(start_angle), int(span_angle))
        
        # Draw indicator dot
        r = size / 2 - 10
        cx, cy = x + size/2, y + size/2
        rad = math.radians(self._angle)
        dx = cx + r * math.cos(rad)
        dy = cy - r * math.sin(rad)
        
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#00d2ff'))
        painter.drawEllipse(int(dx - 4), int(dy - 4), 8, 8)
