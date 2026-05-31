from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel, QGroupBox, QVBoxLayout
from PyQt6.QtCore import Qt

class MeasurementPanel(QGroupBox):
    def __init__(self, title="Mediciones", parent=None):
        super().__init__(title, parent)
        self.layout = QGridLayout(self)
        
        self.measurements = {}
        self.row = 0
        self.col = 0
        
    def add_measurement(self, name: str, key: str, unit: str = ""):
        card = QWidget()
        card.setStyleSheet("""
            QWidget {
                background-color: #0d0f1a;
                border: 1px solid #1c233d;
                border-radius: 4px;
            }
        """)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(8, 8, 8, 8)
        
        lbl_name = QLabel(name)
        lbl_name.setStyleSheet("color: #94a3b8; font-size: 9pt; border: none;")
        
        lbl_val = QLabel("--")
        lbl_val.setStyleSheet("color: #e94560; font-weight: bold; font-size: 13pt; border: none;")
        lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_unit = QLabel(unit)
        lbl_unit.setStyleSheet("color: #94a3b8; font-size: 8pt; border: none;")
        lbl_unit.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        vbox.addWidget(lbl_name)
        vbox.addWidget(lbl_val)
        if unit:
            vbox.addWidget(lbl_unit)
            
        self.layout.addWidget(card, self.row, self.col)
        self.measurements[key] = (lbl_val, unit)
        
        self.col += 1
        if self.col > 3:
            self.col = 0
            self.row += 1
            
    def update_measurement(self, key: str, value: float):
        if key in self.measurements:
            lbl_val, _ = self.measurements[key]
            
            import math
            if value is None or math.isnan(value) or value >= 9.9e36:
                lbl_val.setText("--")
                return
                
            # Format value nicely
            if abs(value) >= 1e6:
                text = f"{value/1e6:.2f} M"
            elif abs(value) >= 1e3:
                text = f"{value/1e3:.2f} k"
            elif abs(value) < 1e-3 and value != 0:
                text = f"{value*1e6:.2f} u"
            elif abs(value) < 1 and value != 0:
                text = f"{value*1e3:.2f} m"
            else:
                text = f"{value:.2f} "
                
            lbl_val.setText(text)
