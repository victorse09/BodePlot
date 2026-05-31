from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QComboBox, 
                             QLineEdit, QPushButton, QLabel, QStackedWidget)
from app.widgets.led_indicator import LedIndicator
from app.svg_icons import SvgIcons

class ConnectionPanel(QWidget):
    def __init__(self, instrument_type="generator", parent=None):
        super().__init__(parent)
        self.instrument_type = instrument_type
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Plugin selection row
        row1 = QHBoxLayout()
        self.plugin_combo = QComboBox()
        self.plugin_combo.setMinimumWidth(200)
        row1.addWidget(QLabel("Instrumento:"))
        row1.addWidget(self.plugin_combo)
        row1.addStretch()
        
        # Connection params stacked widget (changes based on plugin type)
        self.params_stack = QStackedWidget()
        
        # LAN Panel
        self.lan_panel = QWidget()
        lan_layout = QHBoxLayout(self.lan_panel)
        lan_layout.setContentsMargins(0, 0, 0, 0)
        self.ip_input = QLineEdit("192.168.1.84")
        self.port_input = QLineEdit("5555")
        self.port_input.setFixedWidth(60)
        
        lan_icon = QLabel()
        lan_icon.setPixmap(SvgIcons.get_icon('network', '#e0e0e0').pixmap(16, 16))
        lan_layout.addWidget(lan_icon)
        lan_layout.addWidget(QLabel(" IP:"))
        lan_layout.addWidget(self.ip_input)
        lan_layout.addWidget(QLabel("Puerto:"))
        lan_layout.addWidget(self.port_input)
        
        # Serial Panel
        self.serial_panel = QWidget()
        serial_layout = QHBoxLayout(self.serial_panel)
        serial_layout.setContentsMargins(0, 0, 0, 0)
        self.port_combo = QComboBox()
        self.port_combo.setEditable(True)
        self.port_combo.addItem("/dev/ttyUSB0")
        self.baud_combo = QComboBox()
        self.baud_combo.addItems(["9600", "19200", "38400", "57600", "115200"])
        
        serial_icon = QLabel()
        serial_icon.setPixmap(SvgIcons.get_icon('serial', '#e0e0e0').pixmap(16, 16))
        serial_layout.addWidget(serial_icon)
        serial_layout.addWidget(QLabel(" Puerto:"))
        serial_layout.addWidget(self.port_combo)
        serial_layout.addWidget(QLabel("Baud:"))
        serial_layout.addWidget(self.baud_combo)
        
        # USB Panel
        self.usb_panel = QWidget()
        usb_layout = QHBoxLayout(self.usb_panel)
        usb_layout.setContentsMargins(0, 0, 0, 0)
        self.usb_combo = QComboBox()
        self.usb_combo.setEditable(True)
        
        usb_icon = QLabel()
        usb_icon.setPixmap(SvgIcons.get_icon('usb', '#e0e0e0').pixmap(16, 16))
        usb_layout.addWidget(usb_icon)
        usb_layout.addWidget(QLabel(" VISA Resource:"))
        usb_layout.addWidget(self.usb_combo)
        
        self.params_stack.addWidget(self.lan_panel)
        self.params_stack.addWidget(self.serial_panel)
        self.params_stack.addWidget(self.usb_panel)
        
        # Connect button row
        row3 = QHBoxLayout()
        self.btn_connect = QPushButton(SvgIcons.get_icon('connect', '#00e676'), " Conectar")
        self.led = LedIndicator()
        self.lbl_status = QLabel("Desconectado")
        
        row3.addWidget(self.btn_connect)
        row3.addWidget(self.led)
        row3.addWidget(self.lbl_status)
        row3.addStretch()
        
        main_layout.addLayout(row1)
        main_layout.addWidget(self.params_stack)
        main_layout.addLayout(row3)
        
        self.plugin_combo.currentIndexChanged.connect(self._on_plugin_changed)
        
    def set_plugins(self, plugins_dict):
        self.plugin_combo.clear()
        self.plugins_info = plugins_dict
        for name, p_class in plugins_dict.items():
            self.plugin_combo.addItem(name, p_class)
        if self.plugin_combo.count() > 0:
            self._on_plugin_changed(0)
            
    def _on_plugin_changed(self, index):
        if index < 0:
            return
        p_class = self.plugin_combo.itemData(index)
        if p_class and hasattr(p_class, "connection_type"):
            self.set_connection_type(p_class.connection_type)
            
    def set_connection_type(self, conn_type):
        if conn_type == "lan":
            self.params_stack.setCurrentWidget(self.lan_panel)
        elif conn_type == "serial":
            self.params_stack.setCurrentWidget(self.serial_panel)
        elif conn_type == "usb":
            self.params_stack.setCurrentWidget(self.usb_panel)
            
    def get_selected_plugin(self):
        index = self.plugin_combo.currentIndex()
        if index < 0:
            return None
        return self.plugin_combo.itemData(index)
        
    def get_connection_params(self) -> dict:
        p_class = self.get_selected_plugin()
        if not p_class:
            return {}
            
        conn_type = getattr(p_class, "connection_type", "lan")
        if conn_type == "lan":
            return {
                "ip_address": self.ip_input.text(),
                "port": int(self.port_input.text()) if self.port_input.text().isdigit() else 5025
            }
        elif conn_type == "serial":
            return {
                "port": self.port_combo.currentText(),
                "baudrate": int(self.baud_combo.currentText()) if self.baud_combo.currentText().isdigit() else 9600
            }
        elif conn_type == "usb":
            return {
                "resource_name": self.usb_combo.currentText()
            }
        return {}
        
    def set_connected_state(self, connected: bool, error: bool = False, msg: str = ""):
        if error:
            self.led.set_state(LedIndicator.ERROR)
            self.lbl_status.setText(msg if msg else "Error de conexión")
            self.btn_connect.setText(" Conectar")
            self.btn_connect.setIcon(SvgIcons.get_icon('connect', '#00e676'))
        elif connected:
            self.led.set_state(LedIndicator.CONNECTED)
            self.lbl_status.setText(msg if msg else "Conectado")
            self.btn_connect.setText(" Desconectar")
            self.btn_connect.setIcon(SvgIcons.get_icon('disconnect', '#ff5252'))
        else:
            self.led.set_state(LedIndicator.OFF)
            self.lbl_status.setText(msg if msg else "Desconectado")
            self.btn_connect.setText(" Conectar")
            self.btn_connect.setIcon(SvgIcons.get_icon('connect', '#00e676'))
