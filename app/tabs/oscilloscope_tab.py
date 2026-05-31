import numpy as np
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter, 
                             QGroupBox, QPushButton, QComboBox, QDoubleSpinBox, 
                             QCheckBox, QLabel, QGridLayout, QSpinBox, QFileDialog)
from PyQt6.QtCore import Qt, QTimer
from app.widgets.connection_panel import ConnectionPanel
from app.widgets.waveform_display import WaveformDisplay
from app.widgets.measurement_panel import MeasurementPanel
from app.svg_icons import SvgIcons

class OscilloscopeTab(QWidget):
    def __init__(self, plugin_manager=None, parent=None):
        super().__init__(parent)
        self.plugin_manager = plugin_manager
        self.driver = None
        
        main_layout = QVBoxLayout(self)
        
        # Top bar: Connection and global controls
        top_bar = QHBoxLayout()
        self.conn_panel = ConnectionPanel("oscilloscope")
        if self.plugin_manager:
            self.conn_panel.set_plugins(self.plugin_manager.get_oscilloscopes())
            
        control_group = QGroupBox("Controles")
        ctrl_layout = QHBoxLayout(control_group)
        self.btn_run = QPushButton(SvgIcons.get_icon('play', '#00e676'), " Run")
        self.btn_stop = QPushButton(SvgIcons.get_icon('stop', '#ff5252'), " Stop")
        self.btn_single = QPushButton(SvgIcons.get_icon('single', '#00d2ff'), " Single")
        self.btn_auto = QPushButton(SvgIcons.get_icon('autorange', '#ffd740'), " Auto")
        self.btn_force = QPushButton(SvgIcons.get_icon('force_trigger', '#e91e9c'), " Force")
        
        for btn in [self.btn_run, self.btn_stop, self.btn_single, self.btn_auto, self.btn_force]:
            ctrl_layout.addWidget(btn)
            
        top_bar.addWidget(self.conn_panel)
        top_bar.addWidget(control_group)
        top_bar.addStretch()
        
        # Center split: display vs controls
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left side: Display and measurements
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        self.display = WaveformDisplay()
        self.measurements = MeasurementPanel()
        
        # Add some default measurements for visual structure
        self.measurements.add_measurement("Vpp CH1", "vpp_ch1", "V")
        self.measurements.add_measurement("Freq CH1", "freq_ch1", "Hz")
        self.measurements.add_measurement("Vpp CH2", "vpp_ch2", "V")
        self.measurements.add_measurement("Fase CH1-CH2", "phase", "°")
        
        # Screenshot and refresh bar
        display_tools = QHBoxLayout()
        self.btn_screenshot = QPushButton(SvgIcons.get_icon('screenshot'), " Capturar Pantalla")
        self.chk_auto_refresh = QCheckBox("Auto-Actualizar")
        self.sb_refresh_rate = QSpinBox()
        self.sb_refresh_rate.setRange(500, 10000)
        self.sb_refresh_rate.setValue(2000)
        self.sb_refresh_rate.setSuffix(" ms")
        
        display_tools.addWidget(self.btn_screenshot)
        display_tools.addStretch()
        display_tools.addWidget(self.chk_auto_refresh)
        display_tools.addWidget(self.sb_refresh_rate)
        
        left_layout.addWidget(self.display, stretch=1)
        left_layout.addLayout(display_tools)
        left_layout.addWidget(self.measurements)
        
        # Right side: Settings
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Channel settings
        ch_group = QGroupBox("Canales")
        ch_layout = QGridLayout(ch_group)
        self.cb_channel = QComboBox()
        self.cb_channel.addItems(["CH1", "CH2", "CH3", "CH4"])
        
        self.chk_ch_en = QCheckBox("Activar")
        self.chk_ch_en.setChecked(True)
        self.cb_coupling = QComboBox()
        self.cb_coupling.addItems(["DC", "AC", "GND"])
        self.cb_probe = QComboBox()
        self.cb_probe.addItems(["1X", "10X", "100X"])
        
        self.sb_v_div = QComboBox()
        self.sb_v_div.addItems(["1mV", "2mV", "5mV", "10mV", "20mV", "50mV", "100mV", "200mV", "500mV", "1V", "2V", "5V", "10V"])
        self.sb_v_div.setCurrentText("1V")
        
        ch_layout.addWidget(QLabel("Canal:"), 0, 0)
        ch_layout.addWidget(self.cb_channel, 0, 1)
        ch_layout.addWidget(self.chk_ch_en, 1, 0, 1, 2)
        ch_layout.addWidget(QLabel("Acoplamiento:"), 2, 0)
        ch_layout.addWidget(self.cb_coupling, 2, 1)
        ch_layout.addWidget(QLabel("Sonda:"), 3, 0)
        ch_layout.addWidget(self.cb_probe, 3, 1)
        ch_layout.addWidget(QLabel("Escala V/div:"), 4, 0)
        ch_layout.addWidget(self.sb_v_div, 4, 1)
        
        # Timebase settings
        tb_group = QGroupBox("Base de Tiempo")
        tb_layout = QGridLayout(tb_group)
        self.sb_t_div = QComboBox()
        self.sb_t_div.addItems(["1ns", "2ns", "5ns", "10ns", "50ns", "100ns", "500ns", "1us", "10us", "100us", "1ms", "10ms", "100ms", "1s"])
        self.sb_t_div.setCurrentText("1ms")
        tb_layout.addWidget(QLabel("Escala s/div:"), 0, 0)
        tb_layout.addWidget(self.sb_t_div, 0, 1)
        
        # Trigger settings
        trig_group = QGroupBox("Disparo (Trigger)")
        trig_layout = QGridLayout(trig_group)
        self.cb_trig_src = QComboBox()
        self.cb_trig_src.addItems(["CH1", "CH2", "CH3", "CH4", "EXT"])
        self.cb_trig_slope = QComboBox()
        self.cb_trig_slope.addItems(["Subida", "Bajada", "Ambos"])
        self.sb_trig_lvl = QDoubleSpinBox()
        self.sb_trig_lvl.setRange(-50, 50)
        self.sb_trig_lvl.setValue(0.0)
        
        trig_layout.addWidget(QLabel("Fuente:"), 0, 0)
        trig_layout.addWidget(self.cb_trig_src, 0, 1)
        trig_layout.addWidget(QLabel("Pendiente:"), 1, 0)
        trig_layout.addWidget(self.cb_trig_slope, 1, 1)
        trig_layout.addWidget(QLabel("Nivel (V):"), 2, 0)
        trig_layout.addWidget(self.sb_trig_lvl, 2, 1)
        
        right_layout.addWidget(ch_group)
        right_layout.addWidget(tb_group)
        right_layout.addWidget(trig_group)
        right_layout.addStretch()
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([800, 250])
        
        main_layout.addLayout(top_bar)
        main_layout.addWidget(splitter, stretch=1)
        
        # Refresh Timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_waveform_display)
        
        # Connect signals
        self.conn_panel.btn_connect.clicked.connect(self._toggle_connection)
        
        self.btn_run.clicked.connect(self._scope_run)
        self.btn_stop.clicked.connect(self._scope_stop)
        self.btn_single.clicked.connect(self._scope_single)
        self.btn_auto.clicked.connect(self._scope_auto)
        self.btn_force.clicked.connect(self._scope_force)
        self.btn_screenshot.clicked.connect(self._capture_screenshot)
        
        self.chk_auto_refresh.toggled.connect(self._toggle_auto_refresh)
        self.sb_refresh_rate.valueChanged.connect(self._update_refresh_rate)
        
        # Hook up channel controls
        self.cb_channel.currentIndexChanged.connect(self._sync_channel_settings_ui)
        self.chk_ch_en.toggled.connect(self._update_channel_enabled)
        self.cb_coupling.currentIndexChanged.connect(self._update_channel_coupling)
        self.cb_probe.currentIndexChanged.connect(self._update_channel_probe)
        self.sb_v_div.currentIndexChanged.connect(self._update_channel_scale)
        self.sb_t_div.currentIndexChanged.connect(self._update_timebase)
        self.cb_trig_src.currentIndexChanged.connect(self._update_trigger)
        self.cb_trig_slope.currentIndexChanged.connect(self._update_trigger)
        self.sb_trig_lvl.valueChanged.connect(self._update_trigger)
        
    def _toggle_connection(self):
        if self.driver and self.driver.is_connected():
            self.timer.stop()
            self.chk_auto_refresh.setChecked(False)
            
            # Cross-disconnect generator if it's the integrated Hantek AWG
            win = self.window()
            if win and hasattr(win, "gen_tab") and win.gen_tab.driver and hasattr(win.gen_tab.driver, "name") and "Hantek" in win.gen_tab.driver.name:
                try:
                    win.gen_tab._do_disconnect()
                except Exception as e:
                    print(f"Error disconnecting coupled Hantek AWG: {e}")
                    
            try:
                self.driver.disconnect()
            except Exception as e:
                print(f"Error al desconectar: {e}")
            self.driver = None
            self.conn_panel.set_connected_state(False)
            self.statusbar_msg("Osciloscopio desconectado")
        else:
            plugin_class = self.conn_panel.get_selected_plugin()
            if not plugin_class:
                self.conn_panel.set_connected_state(False, error=True, msg="Sin plugin")
                return
                
            params = self.conn_panel.get_connection_params()
            self.conn_panel.led.set_state(self.conn_panel.led.BUSY)
            self.conn_panel.lbl_status.setText("Conectando...")
            
            QTimer.singleShot(100, lambda: self._do_connect(plugin_class, params))
            
    def _do_connect(self, plugin_class, params):
        try:
            self.driver = plugin_class()
            success = self.driver.connect(**params)
            if success and self.driver.is_connected():
                self.conn_panel.set_connected_state(True)
                self.statusbar_msg(f"Osciloscopio conectado: {self.driver.identify()}")
                self._apply_all_settings()
                self.chk_auto_refresh.setChecked(True)
                
                # Cross-connect generator if Hantek is connected
                self._check_and_cross_connect_generator()
            else:
                self.driver = None
                self.conn_panel.set_connected_state(False, error=True, msg="Fallo conexión")
        except Exception as e:
            self.driver = None
            self.conn_panel.set_connected_state(False, error=True, msg=f"Error: {str(e)[:20]}")

    def _check_and_cross_connect_generator(self):
        if self.driver and self.driver.is_connected() and hasattr(self.driver, "has_generator") and self.driver.has_generator():
            # Get the integrated generator driver
            gen_driver = self.driver.get_generator()
            win = self.window()
            if win and hasattr(win, "gen_tab"):
                win.gen_tab.conn_panel.blockSignals(True)
                
                # Set generator driver and sync state
                win.gen_tab.driver = gen_driver
                win.gen_tab.conn_panel.set_connected_state(True)
                win.gen_tab._repopulate_waveforms()
                win.gen_tab._apply_all_settings()
                
                # Select the Hantek AWG in connection panel
                idx = win.gen_tab.conn_panel.plugin_combo.findText("Hantek AWG Integrado")
                if idx >= 0:
                    win.gen_tab.conn_panel.plugin_combo.setCurrentIndex(idx)
                    
                win.gen_tab.conn_panel.blockSignals(False)
                self.statusbar_msg("Hantek DSO2D15: Osciloscopio y Generador Integrado acoplados y conectados.")
            
    def _apply_all_settings(self):
        self._sync_channel_settings_ui()
        self._update_timebase()
        self._update_trigger()
        
    def _sync_channel_settings_ui(self):
        # Syncing UI values to hardware for the selected channel
        self._update_channel_enabled(self.chk_ch_en.isChecked())
        self._update_channel_coupling()
        self._update_channel_probe()
        self._update_channel_scale()
        
    def _update_channel_enabled(self, checked):
        if self.driver and self.driver.is_connected():
            ch = int(self.cb_channel.currentText()[-1])
            try:
                self.driver.set_channel_enabled(ch, checked)
            except Exception as e:
                print(f"Error set_channel_enabled: {e}")
                
    def _update_channel_coupling(self):
        if self.driver and self.driver.is_connected():
            ch = int(self.cb_channel.currentText()[-1])
            coupling = self.cb_coupling.currentText()
            try:
                self.driver.set_channel_coupling(ch, coupling)
            except Exception as e:
                print(f"Error set_channel_coupling: {e}")
                
    def _update_channel_probe(self):
        if self.driver and self.driver.is_connected():
            ch = int(self.cb_channel.currentText()[-1])
            probe = self.cb_probe.currentText()
            try:
                # convert "10X" -> 10.0
                ratio = float(probe.replace("X", ""))
                self.driver.set_channel_probe(ch, ratio)
            except Exception as e:
                print(f"Error set_channel_probe: {e}")
                
    def _update_channel_scale(self):
        if self.driver and self.driver.is_connected():
            ch = int(self.cb_channel.currentText()[-1])
            scale_str = self.sb_v_div.currentText()
            # Convert e.g., "500mV" -> 0.5, "1V" -> 1.0
            try:
                if "mV" in scale_str:
                    val = float(scale_str.replace("mV", "")) / 1e3
                else:
                    val = float(scale_str.replace("V", ""))
                self.driver.set_channel_scale(ch, val)
            except Exception as e:
                print(f"Error set_channel_scale: {e}")
                
    def _update_timebase(self):
        if self.driver and self.driver.is_connected():
            tb_str = self.sb_t_div.currentText()
            # Convert e.g., "100us" -> 100e-6, "2ms" -> 2e-3
            try:
                if "ns" in tb_str:
                    val = float(tb_str.replace("ns", "")) / 1e9
                elif "us" in tb_str:
                    val = float(tb_str.replace("us", "")) / 1e6
                elif "ms" in tb_str:
                    val = float(tb_str.replace("ms", "")) / 1e3
                else:
                    val = float(tb_str.replace("s", ""))
                self.driver.set_timebase(val)
            except Exception as e:
                print(f"Error set_timebase: {e}")
                
    def _update_trigger(self):
        if self.driver and self.driver.is_connected():
            try:
                src_str = self.cb_trig_src.currentText()
                ch = 1 if "EXT" in src_str else int(src_str[-1])
                slope = "POSitive" if "Subida" in self.cb_trig_slope.currentText() else "NEGative"
                level = self.sb_trig_lvl.value()
                
                self.driver.set_trigger_source(ch)
                self.driver.set_trigger_slope(slope)
                self.driver.set_trigger_level(level)
            except Exception as e:
                print(f"Error set_trigger: {e}")
                
    def _scope_run(self):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.run()
                self.statusbar_msg("Osciloscopio en modo RUN")
            except Exception as e:
                self.statusbar_msg(f"Error RUN: {e}")
                
    def _scope_stop(self):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.stop()
                self.statusbar_msg("Osciloscopio detenido (STOP)")
            except Exception as e:
                self.statusbar_msg(f"Error STOP: {e}")
                
    def _scope_single(self):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.single()
                self.statusbar_msg("Osciloscopio en modo SINGLE")
            except Exception as e:
                self.statusbar_msg(f"Error SINGLE: {e}")
                
    def _scope_auto(self):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.auto_trigger()
                self.statusbar_msg("Auto-escala completada")
            except Exception as e:
                self.statusbar_msg(f"Error AUTO: {e}")
                
    def _scope_force(self):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.force_trigger()
                self.statusbar_msg("Disparo forzado")
            except Exception as e:
                self.statusbar_msg(f"Error FORCE: {e}")
                
    def _capture_screenshot(self):
        if not self.driver or not self.driver.is_connected():
            self.statusbar_msg("Error: Conecta el osciloscopio primero")
            return
            
        filepath, _ = QFileDialog.getSaveFileName(self, "Guardar Captura de Pantalla", "", "Imagen BMP (*.bmp);;Imagen PNG (*.png)")
        if filepath:
            try:
                data = self.driver.get_screenshot()
                if data:
                    with open(filepath, "wb") as f:
                        f.write(data)
                    self.statusbar_msg(f"Captura de pantalla guardada en {filepath}")
                else:
                    self.statusbar_msg("Error: No se recibió datos de captura")
            except Exception as e:
                self.statusbar_msg(f"Error capturando pantalla: {e}")
                
    def _toggle_auto_refresh(self, checked):
        if checked:
            self.timer.start(self.sb_refresh_rate.value())
        else:
            self.timer.stop()
            
    def _update_refresh_rate(self, val):
        if self.chk_auto_refresh.isChecked():
            self.timer.start(val)
            
    def _is_bode_running(self) -> bool:
        """Check if the Bode engine is actively sweeping to avoid bus contention."""
        win = self.window()
        if win and hasattr(win, "bode_tab"):
            engine = getattr(win.bode_tab, "engine", None)
            if engine and engine.isRunning():
                return True
        return False

    def _update_waveform_display(self):
        if not self.driver or not self.driver.is_connected():
            return

        # Skip refresh while Bode sweep is active to avoid USB bus contention
        if self._is_bode_running():
            return

        try:
            ch_str = self.cb_channel.currentText()
            ch = int(ch_str[-1])

            # Fetch waveform (driver handles locking internally)
            t, v = self.driver.get_waveform(ch)
            if len(t) == 0 or len(v) == 0:
                return

            self.display.update_waveform(ch, t, v)

            # Mathematical measurements (no SCPI queries needed)
            vpp = float(np.max(v) - np.min(v))

            freq = 0.0
            try:
                v_centered = v - np.mean(v)
                zero_crossings = np.where(np.diff(np.sign(v_centered)))[0]
                if len(zero_crossings) >= 4:
                    periods = []
                    for idx in range(0, len(zero_crossings) - 2, 2):
                        t_diff = t[zero_crossings[idx + 2]] - t[zero_crossings[idx]]
                        if t_diff > 0:
                            periods.append(t_diff)
                    if periods:
                        freq = 1.0 / np.mean(periods)
            except Exception:
                pass

            self.measurements.update_measurement(
                "vpp_ch1" if ch == 1 else "vpp_ch2", vpp
            )
            self.measurements.update_measurement("freq_ch1", freq)

        except Exception as e:
            print(f"Error actualizando osciloscopio: {e}")
            
    def statusbar_msg(self, msg):
        win = self.window()
        if win and hasattr(win, "statusbar"):
            win.statusbar.showMessage(msg, 5000)
            
    def closeEvent(self, event):
        self.timer.stop()
        if self.driver:
            self.driver.disconnect()
        super().closeEvent(event)
