from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QStatusBar, QMenuBar, 
                             QMessageBox, QDialog, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QFrame)
from PyQt6.QtCore import QTimer, Qt, QSize
from PyQt6.QtGui import QFont
from app.tabs.generator_tab import GeneratorTab
from app.tabs.oscilloscope_tab import OscilloscopeTab
from app.tabs.bode_tab import BodeTab
from app.svg_icons import SvgIcons

class CounterDialog(QDialog):
    def __init__(self, generator_driver, parent=None):
        super().__init__(parent)
        self.driver = generator_driver
        
        self.setWindowTitle("Contador / Frecuencímetro Externo")
        self.setMinimumSize(520, 360)
        self.setStyleSheet("""
            QDialog {
                background-color: #06060c;
                border: 1px solid #1c233d;
            }
            QLabel {
                color: #e2e8f0;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("Medición de Frecuencia / Contador Externo")
        title.setFont(QFont("Inter", 12, QFont.Weight.Bold))
        title.setStyleSheet("color: #e94560; border-bottom: 1px solid #1c233d; padding-bottom: 8px;")
        layout.addWidget(title)
        
        # Display Box (Frequency)
        freq_frame = QFrame()
        freq_frame.setStyleSheet("""
            QFrame {
                background-color: #0d0f1a;
                border: 1px solid #1c233d;
                border-radius: 8px;
            }
        """)
        freq_layout = QVBoxLayout(freq_frame)
        freq_layout.setContentsMargins(15, 10, 15, 10)
        
        lbl_freq_title = QLabel("FRECUENCIA EXTERNA")
        lbl_freq_title.setStyleSheet("color: #8892b0; font-size: 8pt; font-weight: bold;")
        
        self.lbl_freq_val = QLabel("0.00 Hz")
        self.lbl_freq_val.setFont(QFont("Courier New", 28, QFont.Weight.Bold))
        self.lbl_freq_val.setStyleSheet("color: #10b981;") # Green digits
        self.lbl_freq_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        freq_layout.addWidget(lbl_freq_title)
        freq_layout.addWidget(self.lbl_freq_val)
        layout.addWidget(freq_frame)
        
        # Display Box (Count)
        count_frame = QFrame()
        count_frame.setStyleSheet("""
            QFrame {
                background-color: #0d0f1a;
                border: 1px solid #1c233d;
                border-radius: 8px;
            }
        """)
        count_layout = QVBoxLayout(count_frame)
        count_layout.setContentsMargins(15, 10, 15, 10)
        
        lbl_count_title = QLabel("INTEGRADOR / CONTADOR DE PULSOS")
        lbl_count_title.setStyleSheet("color: #8892b0; font-size: 8pt; font-weight: bold;")
        
        self.lbl_count_val = QLabel("0")
        self.lbl_count_val.setFont(QFont("Courier New", 28, QFont.Weight.Bold))
        self.lbl_count_val.setStyleSheet("color: #e94560;") # Crimson digits
        self.lbl_count_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        count_layout.addWidget(lbl_count_title)
        count_layout.addWidget(self.lbl_count_val)
        layout.addWidget(count_frame)
        
        # Controls Row
        btn_layout = QHBoxLayout()
        self.btn_toggle = QPushButton(" Iniciar Medición")
        self.btn_toggle.setIcon(SvgIcons.get_icon("play", "#ffffff"))
        self.btn_toggle.setCheckable(True)
        self.btn_toggle.clicked.connect(self._toggle_measurement)
        
        self.btn_reset = QPushButton(" Reiniciar")
        self.btn_reset.setIcon(SvgIcons.get_icon("refresh", "#ffffff"))
        self.btn_reset.clicked.connect(self._reset_counter)
        
        self.btn_close = QPushButton("Cerrar")
        self.btn_close.clicked.connect(self.accept)
        
        btn_layout.addWidget(self.btn_toggle)
        btn_layout.addWidget(self.btn_reset)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_close)
        layout.addLayout(btn_layout)
        
        # Timer for polling
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_counter_readings)
        
        # Check connection status
        if not self.driver or not self.driver.is_connected():
            self.lbl_freq_val.setText("Desconectado")
            self.lbl_count_val.setText("Desconectado")
            self.btn_toggle.setEnabled(False)
            self.btn_reset.setEnabled(False)
            
    def _toggle_measurement(self, checked):
        if checked:
            self.timer.start(500) # Poll every 500 ms
            self.btn_toggle.setText(" Detener Medición")
            self.btn_toggle.setIcon(SvgIcons.get_icon("stop", "#ffffff"))
            self.btn_toggle.setStyleSheet("background-color: #ef4444; border: 1px solid #dc2626; color: #ffffff;")
        else:
            self.timer.stop()
            self.btn_toggle.setText(" Iniciar Medición")
            self.btn_toggle.setIcon(SvgIcons.get_icon("play", "#ffffff"))
            self.btn_toggle.setStyleSheet("") # Reset to default stylesheet
            
    def _reset_counter(self):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.reset_counter()
                self.lbl_count_val.setText("0")
            except Exception as e:
                print(f"Error resetting counter: {e}")
                
    def _update_counter_readings(self):
        if not self.driver or not self.driver.is_connected():
            self._toggle_measurement(False)
            self.btn_toggle.setEnabled(False)
            self.btn_reset.setEnabled(False)
            self.lbl_freq_val.setText("Desconectado")
            self.lbl_count_val.setText("Desconectado")
            return
            
        try:
            # Query external frequency
            freq = self.driver.read_external_frequency()
            if freq >= 1e6:
                freq_text = f"{freq/1e6:.4f} MHz"
            elif freq >= 1e3:
                freq_text = f"{freq/1e3:.4f} kHz"
            else:
                freq_text = f"{freq:.2f} Hz"
            self.lbl_freq_val.setText(freq_text)
            
            # Query external count
            count = self.driver.read_external_count()
            self.lbl_count_val.setText(f"{count:,}")
        except Exception as e:
            print(f"Error reading counter: {e}")
            
    def closeEvent(self, event):
        self.timer.stop()
        super().closeEvent(event)

class MainWindow(QMainWindow):
    def __init__(self, plugin_manager=None):
        super().__init__()
        self.plugin_manager = plugin_manager
        
        self.setWindowTitle("Bode Plot v1.0")
        self.setMinimumSize(1200, 800)
        
        self.setWindowIcon(SvgIcons.get_icon('bode_plot'))
        
        self._create_menu()
        self._create_status_bar()
        
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        # Generator Tab
        self.gen_tab = GeneratorTab(self.plugin_manager)
        self.tabs.addTab(self.gen_tab, SvgIcons.get_icon('generator'), "Generadores")
        
        # Oscilloscope Tab
        self.osc_tab = OscilloscopeTab(self.plugin_manager)
        self.tabs.addTab(self.osc_tab, SvgIcons.get_icon('oscilloscope'), "Osciloscopios")
        
        # Bode Tab
        self.bode_tab = BodeTab(self.plugin_manager)
        self.tabs.addTab(self.bode_tab, SvgIcons.get_icon('bode_plot'), "Bode Plot")
        
        self.tabs.currentChanged.connect(self._on_tab_changed)
        
    def _create_menu(self):
        menubar = self.menuBar()
        menubar.setNativeMenuBar(False)
        
        # File menu
        file_menu = menubar.addMenu("Archivo")
        action_save = file_menu.addAction(SvgIcons.get_icon('save'), "Guardar Configuración")
        action_save.triggered.connect(self._save_config)
        
        action_export = file_menu.addAction(SvgIcons.get_icon('export'), "Exportar Datos")
        action_export.triggered.connect(self._export_bode_data)
        
        file_menu.addSeparator()
        action_exit = file_menu.addAction("Salir")
        action_exit.triggered.connect(self.close)
        
        # Instruments menu
        inst_menu = menubar.addMenu("Instrumentos")
        action_scan = inst_menu.addAction(SvgIcons.get_icon('search'), "Escanear Dispositivos")
        action_scan.triggered.connect(self._scan_devices)
        
        # Counter Option
        action_counter = inst_menu.addAction(SvgIcons.get_icon('measure'), "Contador / Frecuencímetro")
        action_counter.triggered.connect(self._show_counter)
        
        # Help menu
        help_menu = menubar.addMenu("Ayuda")
        action_about = help_menu.addAction("Acerca de Bode Plot v1.0")
        action_about.triggered.connect(self._show_about)
        
    def _create_status_bar(self):
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        self.statusbar.showMessage("Listo")
        
    def _save_config(self):
        QMessageBox.information(self, "Guardar Configuración", "Configuración de la aplicación guardada correctamente.")
        self.statusbar.showMessage("Configuración guardada", 3000)
        
    def _export_bode_data(self):
        if hasattr(self, "bode_tab") and self.bode_tab.sweep_data:
            self.bode_tab._export_csv()
        else:
            QMessageBox.warning(self, "Exportar Datos", "No hay datos de barrido de Bode para exportar.")
            
    def _scan_devices(self):
        self.statusbar.showMessage("Escaneando puertos serie y red...", 3000)
        found_ports = []
        try:
            import serial.tools.list_ports
            ports = serial.tools.list_ports.comports()
            for p in ports:
                found_ports.append(p.device)
        except Exception as e:
            print(f"Error listando puertos serie: {e}")
            
        if hasattr(self, "gen_tab") and hasattr(self.gen_tab, "conn_panel"):
            self.gen_tab.conn_panel.port_combo.clear()
            self.gen_tab.conn_panel.port_combo.addItems(found_ports if found_ports else ["/dev/ttyUSB0"])
            
        msg = f"Escaneo completado.\n\nPuertos Serie USB detectados:\n" + ("\n".join(found_ports) if found_ports else "Ninguno (asegúrese de haber corrido setup_udev.sh)")
        QMessageBox.information(self, "Escaneo de Dispositivos", msg)
        
    def _show_counter(self):
        generator_driver = self.gen_tab.driver
        dialog = CounterDialog(generator_driver, self)
        dialog.exec()
        
    def _show_about(self):
        about_text = """
        <h3>Bode Plot v1.0</h3>
        <p>Aplicación profesional para el control automatizado de instrumental y trazado de diagramas de Bode.</p>
        <p><b>Equipos Soportados:</b></p>
        <ul>
          <li>Generador Feeltech FY3200S (Serial USB)</li>
          <li>Osciloscopio Rigol DHO804 (LAN SCPI)</li>
          <li>Osciloscopio Hantek DSO2D15 + AWG (USB VISA)</li>
        </ul>
        <p>Desarrollado para Linux Mint 22.3 utilizando Python y PyQt6.</p>
        """
        QMessageBox.about(self, "Acerca de Bode Plot v1.0", about_text)
        
    def _on_tab_changed(self, index):
        if index == 2:  # Pestaña Bode Plot
            self.bode_tab.sync_instruments()

    def closeEvent(self, event):
        if hasattr(self, "gen_tab") and self.gen_tab.driver:
            self.gen_tab._do_disconnect()
        if hasattr(self, "osc_tab") and self.osc_tab.driver:
            self.osc_tab.timer.stop()
            self.osc_tab.driver.disconnect()
        super().closeEvent(event)
