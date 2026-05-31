from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt

class DarkTheme:
    @staticmethod
    def apply(app):
        app.setStyle("Fusion")
        
        # Premium Crimson-themed Dark Palette
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.ColorRole.Window, QColor(6, 6, 12))         # Deep Black/Navy
        dark_palette.setColor(QPalette.ColorRole.WindowText, QColor(226, 232, 240)) # Slate White
        dark_palette.setColor(QPalette.ColorRole.Base, QColor(13, 15, 26))          # Slate Dark Panel
        dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(19, 22, 37)) # Alternate Surface
        dark_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(226, 232, 240))
        dark_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(13, 15, 26))
        dark_palette.setColor(QPalette.ColorRole.Text, QColor(226, 232, 240))
        dark_palette.setColor(QPalette.ColorRole.Button, QColor(19, 22, 37))
        dark_palette.setColor(QPalette.ColorRole.ButtonText, QColor(226, 232, 240))
        dark_palette.setColor(QPalette.ColorRole.BrightText, QColor(233, 69, 96))   # Crimson Red
        dark_palette.setColor(QPalette.ColorRole.Link, QColor(233, 69, 96))
        dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(233, 69, 96))
        dark_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))

        app.setPalette(dark_palette)
        
        # Premium Custom Stylesheet to match "DataLogger Manager" premium theme
        app.setStyleSheet("""
            QToolTip { 
                color: #e2e8f0; 
                background-color: #131625; 
                border: 1px solid #1c233d; 
            }
            QGroupBox {
                border: 1px solid #1c233d;
                border-radius: 6px;
                margin-top: 2.5ex;
                font-weight: bold;
                font-size: 9.5pt;
                color: #e94560; /* Crimson Red Header */
                padding: 10px;
                background-color: #0d0f1a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                background-color: #131625;
                border: 1px solid #1c233d;
                border-radius: 4px;
                padding: 6px 16px;
                color: #e2e8f0;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #191d32;
                border: 1px solid #e94560; /* Crimson Hover Border */
            }
            QPushButton:pressed {
                background-color: #e94560;
                color: #ffffff;
            }
            
            /* Green/Red buttons styling inside app */
            QPushButton[text*="Conectar"], QPushButton[text*="Run"], QPushButton[text*="Iniciar"] {
                background-color: #10b981; /* Emerald Green */
                border: 1px solid #059669;
                color: #ffffff;
                font-weight: bold;
            }
            QPushButton[text*="Conectar"]:hover, QPushButton[text*="Run"]:hover, QPushButton[text*="Iniciar"]:hover {
                background-color: #059669;
            }
            QPushButton[text*="Desconectar"], QPushButton[text*="Stop"], QPushButton[text*="Detener"], QPushButton[text*="Salir"] {
                background-color: #ef4444; /* Ruby Red */
                border: 1px solid #dc2626;
                color: #ffffff;
                font-weight: bold;
            }
            QPushButton[text*="Desconectar"]:hover, QPushButton[text*="Stop"]:hover, QPushButton[text*="Detener"]:hover, QPushButton[text*="Salir"]:hover {
                background-color: #dc2626;
            }
            
            QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {
                background-color: #0d0f1a;
                border: 1px solid #1c233d;
                border-radius: 4px;
                padding: 4px;
                color: #e2e8f0;
            }
            QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus {
                border: 1px solid #e94560; /* Crimson focus */
            }
            QTabWidget::pane {
                border: 1px solid #1c233d;
                background-color: #06060c;
                border-radius: 4px;
            }
            QTabBar::tab {
                background: #0d0f1a;
                color: #e2e8f0;
                border: 1px solid #1c233d;
                padding: 10px 24px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                font-weight: 500;
            }
            QTabBar::tab:hover {
                background: #131625;
            }
            QTabBar::tab:selected {
                background: #131625;
                color: #e94560;
                border-bottom: 2px solid #e94560; /* Crimson underline highlight matching DataLogger Manager */
            }
            QMenuBar {
                background-color: #06060c;
                color: #e2e8f0;
                border-bottom: 1px solid #1c233d;
            }
            QMenuBar::item:selected {
                background-color: #131625;
                color: #e94560;
            }
            QMenu {
                background-color: #131625;
                color: #e2e8f0;
                border: 1px solid #1c233d;
            }
            QMenu::item:selected {
                background-color: #e94560;
                color: #ffffff;
            }
            QProgressBar {
                border: 1px solid #1c233d;
                border-radius: 4px;
                text-align: center;
                background-color: #0d0f1a;
                color: #ffffff;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background-color: #e94560; /* Crimson Progress Chunk */
                width: 8px;
                margin: 0.5px;
            }
            QStatusBar {
                background-color: #06060c;
                color: #8892b0;
                border-top: 1px solid #1c233d;
            }
            QTableWidget {
                background-color: #0d0f1a;
                gridline-color: #1c233d;
                border: 1px solid #1c233d;
                color: #e2e8f0;
            }
            QHeaderView::section {
                background-color: #131625;
                color: #e2e8f0;
                border: 1px solid #1c233d;
                padding: 4px;
            }
        """)
