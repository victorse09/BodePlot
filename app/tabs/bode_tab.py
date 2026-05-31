from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter, 
                             QGroupBox, QPushButton, QComboBox, QDoubleSpinBox, 
                             QCheckBox, QLabel, QGridLayout, QSpinBox, QProgressBar, QTableWidget, QTableWidgetItem, QFileDialog)
from PyQt6.QtCore import Qt
from app.widgets.bode_plot_widget import BodePlotWidget
from app.svg_icons import SvgIcons

class BodeTab(QWidget):
    def __init__(self, plugin_manager=None, parent=None):
        super().__init__(parent)
        self.plugin_manager = plugin_manager
        self.engine = None
        self.sweep_data = []  # Stores (freq, gain, phase)
        
        main_layout = QVBoxLayout(self)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left Panel (Settings)
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # Instrument selection
        inst_group = QGroupBox("Instrumentos")
        inst_layout = QVBoxLayout(inst_group)
        self.cb_gen = QComboBox()
        self.cb_osc = QComboBox()
        if self.plugin_manager:
            for name, p_class in self.plugin_manager.get_generators().items():
                self.cb_gen.addItem(name, p_class)
            for name, p_class in self.plugin_manager.get_oscilloscopes().items():
                self.cb_osc.addItem(name, p_class)
        inst_layout.addWidget(QLabel("Generador:"))
        inst_layout.addWidget(self.cb_gen)
        inst_layout.addWidget(QLabel("Osciloscopio:"))
        inst_layout.addWidget(self.cb_osc)
        
        # Sweep params
        sweep_group = QGroupBox("Parámetros de Barrido")
        sweep_layout = QGridLayout(sweep_group)
        
        self.sb_fstart = QDoubleSpinBox()
        self.sb_fstart.setRange(0.1, 24e6)
        self.sb_fstart.setValue(10)
        self.sb_fstart.setSuffix(" Hz")
        
        self.sb_fstop = QDoubleSpinBox()
        self.sb_fstop.setRange(0.1, 24e6)
        self.sb_fstop.setValue(100e3)
        self.sb_fstop.setSuffix(" Hz")
        
        self.sb_points = QSpinBox()
        self.sb_points.setRange(5, 100)
        self.sb_points.setValue(10)
        
        self.sb_amp = QDoubleSpinBox()
        self.sb_amp.setRange(0.1, 20)
        self.sb_amp.setValue(2.0)
        self.sb_amp.setSuffix(" Vpp")
        
        sweep_layout.addWidget(QLabel("Frec. Inicial:"), 0, 0)
        sweep_layout.addWidget(self.sb_fstart, 0, 1)
        sweep_layout.addWidget(QLabel("Frec. Final:"), 1, 0)
        sweep_layout.addWidget(self.sb_fstop, 1, 1)
        sweep_layout.addWidget(QLabel("Pts/Década:"), 2, 0)
        sweep_layout.addWidget(self.sb_points, 2, 1)
        sweep_layout.addWidget(QLabel("Amplitud:"), 3, 0)
        sweep_layout.addWidget(self.sb_amp, 3, 1)
        
        # Channel mapping
        ch_layout = QHBoxLayout()
        self.cb_ch_in = QComboBox()
        self.cb_ch_in.addItems(["CH1", "CH2", "CH3", "CH4"])
        self.cb_ch_out = QComboBox()
        self.cb_ch_out.addItems(["CH2", "CH1", "CH3", "CH4"])
        ch_layout.addWidget(QLabel("Entrada:"))
        ch_layout.addWidget(self.cb_ch_in)
        ch_layout.addWidget(QLabel("Salida:"))
        ch_layout.addWidget(self.cb_ch_out)
        sweep_layout.addLayout(ch_layout, 4, 0, 1, 2)
        
        # Advanced settings
        adv_group = QGroupBox("Avanzado")
        adv_layout = QGridLayout(adv_group)
        
        self.cb_phase_method = QComboBox()
        self.cb_phase_method.addItems(["FFT", "Correlación Cruzada", "Medición de Osciloscopio"])
        
        self.cb_settling = QComboBox()
        self.cb_settling.addItems(["Automático", "Largo (Preciso)", "Corto (Rápido)"])
        
        self.chk_autorange = QCheckBox("Auto-rango habilitado")
        self.chk_autorange.setChecked(True)
        
        self.chk_show_3db = QCheckBox("Marcar punto de -3 dB")
        self.chk_show_3db.setChecked(False)
        
        adv_layout.addWidget(QLabel("Cálculo de Fase:"), 0, 0)
        adv_layout.addWidget(self.cb_phase_method, 0, 1)
        adv_layout.addWidget(QLabel("Asentamiento:"), 1, 0)
        adv_layout.addWidget(self.cb_settling, 1, 1)
        adv_layout.addWidget(self.chk_autorange, 2, 0, 1, 2)
        adv_layout.addWidget(self.chk_show_3db, 3, 0, 1, 2)
        
        left_layout.addWidget(inst_group)
        left_layout.addWidget(sweep_group)
        left_layout.addWidget(adv_group)
        left_layout.addStretch()
        
        # Center Panel (Plot)
        self.plot_widget = BodePlotWidget()
        
        # Right Panel (Data Table)
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Freq (Hz)", "Ganancia (dB)", "Fase (°)"])
        
        export_layout = QHBoxLayout()
        self.btn_export_csv = QPushButton(SvgIcons.get_icon('save'), " CSV")
        self.btn_export_png = QPushButton(SvgIcons.get_icon('export'), " PNG")
        export_layout.addWidget(self.btn_export_csv)
        export_layout.addWidget(self.btn_export_png)
        
        right_layout.addWidget(self.table)
        right_layout.addLayout(export_layout)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(self.plot_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([250, 700, 250])
        
        main_layout.addWidget(splitter, stretch=1)
        
        # Bottom Bar
        bottom_bar = QHBoxLayout()
        self.btn_start = QPushButton(SvgIcons.get_icon('play', '#00e676'), " Iniciar Barrido Bode")
        self.btn_pause = QPushButton(SvgIcons.get_icon('pause', '#ffd740'), " Pausa")
        self.btn_stop = QPushButton(SvgIcons.get_icon('stop', '#ff5252'), " Detener")
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.lbl_status = QLabel("Listo")
        
        bottom_bar.addWidget(self.btn_start)
        bottom_bar.addWidget(self.btn_pause)
        bottom_bar.addWidget(self.btn_stop)
        bottom_bar.addWidget(self.progress_bar, stretch=1)
        bottom_bar.addWidget(self.lbl_status)
        
        main_layout.addLayout(bottom_bar)
        
        # Connect signals
        self.btn_start.clicked.connect(self._start_sweep)
        self.btn_pause.clicked.connect(self._pause_sweep)
        self.btn_stop.clicked.connect(self._stop_sweep)
        self.btn_export_csv.clicked.connect(self._export_csv)
        self.btn_export_png.clicked.connect(self._export_png)
        self.chk_show_3db.toggled.connect(self.plot_widget.set_show_3db)
        
        self.btn_pause.setEnabled(False)
        self.btn_stop.setEnabled(False)
        
    def _start_sweep(self):
        if self.engine and self.engine.isRunning():
            if self.engine._is_paused:
                self.engine.pause(False)
                self.btn_start.setEnabled(False)
                self.btn_pause.setEnabled(True)
                self.btn_pause.setText(" Pausa")
                self.btn_stop.setEnabled(True)
                self.lbl_status.setText("Barrido reanudado...")
            return
            
        win = self.window()
        if not win or not hasattr(win, "gen_tab") or not hasattr(win, "osc_tab"):
            self.lbl_status.setText("Error: Ventana principal no accesible")
            return
            
        generator = win.gen_tab.driver
        oscilloscope = win.osc_tab.driver
        
        if not generator or not generator.is_connected():
            self.lbl_status.setText("Error: Conecta el generador primero")
            return
        if not oscilloscope or not oscilloscope.is_connected():
            self.lbl_status.setText("Error: Conecta el osciloscopio primero")
            return
            
        # Store auto-refresh state and pause active scope refresh
        self._was_osc_auto_refresh = win.osc_tab.chk_auto_refresh.isChecked()
        win.osc_tab.chk_auto_refresh.setChecked(False)
        
        self.sweep_data = []
        self.plot_widget.clear()
        self.table.setRowCount(0)
        self.progress_bar.setValue(0)
        
        params = {
            'f_start': self.sb_fstart.value(),
            'f_stop': self.sb_fstop.value(),
            'points_per_decade': self.sb_points.value(),
            'amplitude': self.sb_amp.value(),
            'ch_in': int(self.cb_ch_in.currentText()[-1]),
            'ch_out': int(self.cb_ch_out.currentText()[-1]),
            'phase_method': self.cb_phase_method.currentText()
        }
        
        from app.core.bode_engine import BodeEngine
        self.engine = BodeEngine(generator, oscilloscope, params)
        
        self.engine.point_measured.connect(self._on_point_measured)
        self.engine.progress.connect(self.progress_bar.setValue)
        self.engine.status_changed.connect(self.lbl_status.setText)
        self.engine.error.connect(self._on_engine_error)
        self.engine.finished.connect(self._on_engine_finished)
        
        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_stop.setEnabled(True)
        self.btn_pause.setText(" Pausa")
        
        self.engine.start()
        
    def _pause_sweep(self):
        if self.engine and self.engine.isRunning():
            is_paused = not self.engine._is_paused
            self.engine.pause(is_paused)
            if is_paused:
                self.btn_start.setEnabled(True)
                self.btn_pause.setText("Reanudar")
                self.lbl_status.setText("Barrido pausado")
            else:
                self.btn_start.setEnabled(False)
                self.btn_pause.setText(" Pausa")
                self.lbl_status.setText("Barrido en curso...")
                
    def _restore_oscilloscope_settings(self):
        win = self.window()
        if win and hasattr(win, "osc_tab"):
            # 1. Restore timebase and trigger settings from UI
            if win.osc_tab.driver and win.osc_tab.driver.is_connected():
                try:
                    win.osc_tab._apply_all_settings()
                except Exception as e:
                    print(f"Error restoring oscilloscope settings: {e}")
            
            # 2. Restore auto-refresh checkbox state
            if hasattr(self, "_was_osc_auto_refresh") and self._was_osc_auto_refresh:
                win.osc_tab.chk_auto_refresh.setChecked(True)

    def _stop_sweep(self):
        if self.engine:
            self.engine.stop()
            self.engine.wait()
            self.engine = None
            
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_pause.setText(" Pausa")
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Barrido detenido")
        self._restore_oscilloscope_settings()
        
    def _on_point_measured(self, freq, gain_db, phase_deg):
        self.sweep_data.append((freq, gain_db, phase_deg))
        self.plot_widget.add_point(freq, gain_db, phase_deg)
        
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(f"{freq:.1f}"))
        self.table.setItem(row, 1, QTableWidgetItem(f"{gain_db:.2f}"))
        self.table.setItem(row, 2, QTableWidgetItem(f"{phase_deg:.1f}"))
        self.table.scrollToBottom()
        
    def _on_engine_error(self, err_msg):
        self.lbl_status.setText(f"Error: {err_msg}")
        self._restore_oscilloscope_settings()
        
    def _on_engine_finished(self):
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.btn_pause.setText(" Pausa")
        self._restore_oscilloscope_settings()
        
    def _export_csv(self):
        if not self.sweep_data:
            self.lbl_status.setText("No hay datos para exportar")
            return
            
        from datetime import datetime
        date_str = datetime.now().strftime("%Y%m%d")
        default_name = f"GrafBode_{date_str}_data001.csv"
        
        filepath, _ = QFileDialog.getSaveFileName(self, "Exportar Datos CSV", default_name, "Datos CSV (*.csv)")
        if filepath:
            if not filepath.lower().endswith('.csv'):
                filepath += '.csv'
            from app.core.data_export import export_csv
            freqs = [pt[0] for pt in self.sweep_data]
            gains = [pt[1] for pt in self.sweep_data]
            phases = [pt[2] for pt in self.sweep_data]
            try:
                export_csv(filepath, freqs, gains, phases)
                self.lbl_status.setText(f"Datos exportados a {filepath}")
            except Exception as e:
                self.lbl_status.setText(f"Error al exportar: {e}")
                
    def _export_png(self):
        if not self.sweep_data:
            self.lbl_status.setText("No hay gráfica para exportar")
            return
            
        from datetime import datetime
        date_str = datetime.now().strftime("%Y%m%d")
        default_name = f"GrafBode_{date_str}_img001.png"
        
        filepath, _ = QFileDialog.getSaveFileName(self, "Exportar Gráfica PNG", default_name, "Imagen PNG (*.png)")
        if filepath:
            if not filepath.lower().endswith('.png'):
                filepath += '.png'
            from app.core.data_export import export_png
            try:
                export_png(filepath, self.plot_widget.figure)
                self.lbl_status.setText(f"Gráfica guardada en {filepath}")
            except Exception as e:
                self.lbl_status.setText(f"Error al guardar gráfica: {e}")
                
    def sync_instruments(self):
        win = self.window()
        if not win:
            return
            
        # Sync Generator
        gen_tab = getattr(win, "gen_tab", None)
        if gen_tab and gen_tab.driver and gen_tab.driver.is_connected():
            driver_name = gen_tab.driver.name
            for i in range(self.cb_gen.count()):
                p_class = self.cb_gen.itemData(i)
                if p_class and p_class.name == driver_name:
                    self.cb_gen.blockSignals(True)
                    self.cb_gen.setCurrentIndex(i)
                    self.cb_gen.blockSignals(False)
                    break
                    
        # Sync Oscilloscope
        osc_tab = getattr(win, "osc_tab", None)
        if osc_tab and osc_tab.driver and osc_tab.driver.is_connected():
            driver_name = osc_tab.driver.name
            for i in range(self.cb_osc.count()):
                p_class = self.cb_osc.itemData(i)
                if p_class and p_class.name == driver_name:
                    self.cb_osc.blockSignals(True)
                    self.cb_osc.setCurrentIndex(i)
                    self.cb_osc.blockSignals(False)
                    break

    def closeEvent(self, event):
        self._stop_sweep()
        super().closeEvent(event)
