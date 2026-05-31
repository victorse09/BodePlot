from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QRadialGradient, QPen
from PyQt6.QtCore import Qt, QSize, QTimer, QPointF

class LedIndicator(QWidget):
    # States
    OFF = 0
    CONNECTED = 1
    ERROR = 2
    BUSY = 3

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(16, 16)
        self._state = self.OFF
        
        self.colors = {
            self.OFF: QColor('#555555'),
            self.CONNECTED: QColor('#00e676'),
            self.ERROR: QColor('#ff5252'),
            self.BUSY: QColor('#ffd740')
        }
        
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._toggle_blink)
        self._blink_on = True

    def set_state(self, state):
        self._state = state
        if state == self.BUSY:
            self._timer.start(500)
        else:
            self._timer.stop()
            self._blink_on = True
        self.update()

    def _toggle_blink(self):
        self._blink_on = not self._blink_on
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        margin = 2
        
        color = self.colors.get(self._state, self.colors[self.OFF])
        if self._state == self.BUSY and not self._blink_on:
            color = self.colors[self.OFF]

        # Draw glow if not OFF
        if self._state != self.OFF and self._blink_on:
            glow = QRadialGradient(QPointF(rect.center()), rect.width() / 2.0)
            glow.setColorAt(0, color)
            glow.setColorAt(1, QColor(0, 0, 0, 0))
            painter.setBrush(glow)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(rect)

        # Draw LED body
        led_rect = rect.adjusted(margin, margin, -margin, -margin)
        gradient = QRadialGradient(QPointF(led_rect.center()), led_rect.width() / 2.0)
        gradient.setColorAt(0, color.lighter(150))
        gradient.setColorAt(1, color.darker(150))
        
        painter.setBrush(gradient)
        painter.setPen(QPen(QColor('#1a1a2e'), 1))
        painter.drawEllipse(led_rect)
