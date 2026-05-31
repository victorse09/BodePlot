from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, 
                             QPushButton, QDoubleSpinBox, QComboBox, QLabel, QGridLayout, QSpinBox)
from PyQt6.QtCore import QTimer, QSize
from app.widgets.connection_panel import ConnectionPanel
from app.widgets.dial_widget import DialWidget
from app.svg_icons import SvgIcons

class GeneratorTab(QWidget):
    def __init__(self, plugin_manager=None, parent=None):
        super().__init__(parent)
        self.plugin_manager = plugin_manager
        self.driver = None
        self.channels = {1: {}, 2: {}}
        
        main_layout = QHBoxLayout(self)
        
        # Left Panel (Connection + Sweep)
        left_panel = QVBoxLayout()
        
        # Connection
        conn_group = QGroupBox("Conexión Generador")
        conn_layout = QVBoxLayout(conn_group)
        self.conn_panel = ConnectionPanel("generator")
        if self.plugin_manager:
            self.conn_panel.set_plugins(self.plugin_manager.get_generators())
        conn_layout.addWidget(self.conn_panel)
        
        # Sweep Panel
        sweep_group = QGroupBox("Barrido de Frecuencia (Sweep)")
        sweep_layout = QGridLayout(sweep_group)
        
        self.sb_sweep_start = QDoubleSpinBox()
        self.sb_sweep_start.setRange(0.01, 24e6)
        self.sb_sweep_start.setValue(100)
        
        self.sb_sweep_end = QDoubleSpinBox()
        self.sb_sweep_end.setRange(0.01, 24e6)
        self.sb_sweep_end.setValue(10000)
        
        self.sb_sweep_time = QDoubleSpinBox()
        self.sb_sweep_time.setRange(0.1, 999)
        self.sb_sweep_time.setValue(1.0)
        
        self.cb_sweep_mode = QComboBox()
        self.cb_sweep_mode.addItems(["Lineal", "Logarítmico"])
        
        sweep_layout.addWidget(QLabel("Frec. Inicial (Hz):"), 0, 0)
        sweep_layout.addWidget(self.sb_sweep_start, 0, 1)
        sweep_layout.addWidget(QLabel("Frec. Final (Hz):"), 1, 0)
        sweep_layout.addWidget(self.sb_sweep_end, 1, 1)
        sweep_layout.addWidget(QLabel("Tiempo (s):"), 2, 0)
        sweep_layout.addWidget(self.sb_sweep_time, 2, 1)
        sweep_layout.addWidget(QLabel("Modo:"), 3, 0)
        sweep_layout.addWidget(self.cb_sweep_mode, 3, 1)
        
        btn_layout = QHBoxLayout()
        self.btn_sweep_start = QPushButton(SvgIcons.get_icon('play', '#00e676'), " Iniciar Barrido")
        self.btn_sweep_stop = QPushButton(SvgIcons.get_icon('stop', '#ff5252'), " Detener")
        btn_layout.addWidget(self.btn_sweep_start)
        btn_layout.addWidget(self.btn_sweep_stop)
        sweep_layout.addLayout(btn_layout, 4, 0, 1, 2)
        
        left_panel.addWidget(conn_group)
        left_panel.addWidget(sweep_group)
        left_panel.addStretch()
        
        # Right Panel (Channels)
        right_panel = QVBoxLayout()
        self.ch1_panel = self._create_channel_panel(1)
        self.ch2_panel = self._create_channel_panel(2)
        
        right_panel.addWidget(self.ch1_panel)
        right_panel.addWidget(self.ch2_panel)
        
        main_layout.addLayout(left_panel, 1)
        main_layout.addLayout(right_panel, 2)
        
        # Hook up connection events
        self.conn_panel.btn_connect.clicked.connect(self._toggle_connection)
        
        # Hook up channel signals
        self._connect_channel_signals(1)
        self._connect_channel_signals(2)
        
    def _create_channel_panel(self, ch: int) -> QGroupBox:
        group = QGroupBox(f"Canal {ch}")
        layout = QVBoxLayout(group)
        
        # Waveform selector dropdown with SVG icons
        wave_layout = QHBoxLayout()
        cb_waveform = QComboBox()
        cb_waveform.setIconSize(QSize(18, 18))
        
        waveforms = [
            ('Senoidal', 'sine_wave'),
            ('Cuadrada', 'square_wave'),
            ('Pulso', 'pulse_wave'),
            ('Triangular', 'triangle_wave'),
            ('Sierra', 'triangle_wave'),
            ('Sierra Neg.', 'triangle_wave'),
            ('Salida DC', 'dc_wave'),
            ('Preset 1', 'arbitrary_wave'),
            ('Preset 2', 'arbitrary_wave'),
            ('Preset 3', 'arbitrary_wave'),
            ('Preset 4', 'arbitrary_wave'),
            ('Preset 5', 'arbitrary_wave'),
            ('Preset 6', 'arbitrary_wave'),
            ('Preset 7', 'arbitrary_wave'),
            ('Preset 8', 'arbitrary_wave'),
            ('Preset 9', 'arbitrary_wave'),
            ('Preset 10', 'arbitrary_wave'),
            ('Arbitraria 1', 'arbitrary_wave'),
            ('Arbitraria 2', 'arbitrary_wave'),
            ('Arbitraria 3', 'arbitrary_wave'),
            ('Arbitraria 4', 'arbitrary_wave')
        ]
        
        for name, icon_name in waveforms:
            icon = SvgIcons.get_icon(icon_name, '#e94560')
            cb_waveform.addItem(icon, name, name)
            
        wave_layout.addWidget(QLabel("Forma de Onda:"))
        wave_layout.addWidget(cb_waveform, stretch=1)
        
        # Parameters grid
        param_layout = QGridLayout()
        
        # Freq
        sb_freq = QDoubleSpinBox()
        sb_freq.setRange(0.01, 24e6)
        sb_freq.setValue(1000)
        cb_unit = QComboBox()
        cb_unit.addItems(["Hz", "kHz", "MHz"])
        
        # Dial
        dial = DialWidget()
        dial.setFixedSize(60, 60)
        
        param_layout.addWidget(QLabel("Frecuencia:"), 0, 0)
        param_layout.addWidget(sb_freq, 0, 1)
        param_layout.addWidget(cb_unit, 0, 2)
        param_layout.addWidget(dial, 0, 3, 2, 1)
        
        # Amp
        sb_amp = QDoubleSpinBox()
        sb_amp.setRange(0, 20)
        sb_amp.setValue(5.0)
        param_layout.addWidget(QLabel("Amplitud (Vpp):"), 1, 0)
        param_layout.addWidget(sb_amp, 1, 1, 1, 2)
        
        # Offset
        sb_offset = QDoubleSpinBox()
        sb_offset.setRange(-10, 10)
        sb_offset.setValue(0.0)
        param_layout.addWidget(QLabel("Offset DC (V):"), 2, 0)
        param_layout.addWidget(sb_offset, 2, 1, 1, 2)
        
        # Duty
        sb_duty = QDoubleSpinBox()
        sb_duty.setRange(0.1, 99.9)
        sb_duty.setValue(50.0)
        param_layout.addWidget(QLabel("Ciclo de Trabajo (%):"), 3, 0)
        param_layout.addWidget(sb_duty, 3, 1, 1, 2)
        
        # Phase (only CH2)
        sb_phase = None
        if ch == 2:
            sb_phase = QSpinBox()
            sb_phase.setRange(0, 359)
            sb_phase.setValue(0)
            param_layout.addWidget(QLabel("Fase (°):"), 4, 0)
            param_layout.addWidget(sb_phase, 4, 1, 1, 2)
            
        # Output toggle
        btn_output = QPushButton("Salida OFF")
        btn_output.setCheckable(True)
        btn_output.setStyleSheet("QPushButton:checked { background-color: #10b981; color: #ffffff; }")
        
        layout.addLayout(wave_layout)
        layout.addLayout(param_layout)
        layout.addWidget(btn_output)
        
        # Store widget references
        self.channels[ch] = {
            'cb_waveform': cb_waveform,
            'sb_freq': sb_freq,
            'cb_unit': cb_unit,
            'dial': dial,
            'sb_amp': sb_amp,
            'sb_offset': sb_offset,
            'sb_duty': sb_duty,
            'sb_phase': sb_phase,
            'btn_output': btn_output
        }
        
        return group
        
    def _connect_channel_signals(self, ch: int):
        c = self.channels[ch]
        
        c['cb_waveform'].currentIndexChanged.connect(lambda idx: self._set_waveform(ch, c['cb_waveform'].itemText(idx)))
        c['sb_freq'].valueChanged.connect(lambda: self._update_frequency(ch))
        c['cb_unit'].currentIndexChanged.connect(lambda: self._update_frequency(ch))
        c['dial'].valueChanged.connect(lambda v: self._on_dial_changed(ch, v))
        
        c['sb_amp'].valueChanged.connect(lambda v: self._set_amplitude(ch, v))
        c['sb_offset'].valueChanged.connect(lambda v: self._set_offset(ch, v))
        c['sb_duty'].valueChanged.connect(lambda v: self._set_duty_cycle(ch, v))
        
        if ch == 2 and c['sb_phase']:
            c['sb_phase'].valueChanged.connect(lambda v: self._set_phase(ch, v))
            
        c['btn_output'].toggled.connect(lambda checked: self._set_output(ch, checked))
        
    def _toggle_connection(self):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.disconnect()
            except Exception as e:
                print(f"Error al desconectar: {e}")
            self.driver = None
            self.conn_panel.set_connected_state(False)
            self.statusbar_msg("Generador desconectado")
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
            
            # Special case: Hantek AWG Integrado shares the VISA session with Hantek DSO2D15 scope!
            win = self.window()
            if plugin_class.__name__ == "HantekAWGDriver" and win and hasattr(win, "osc_tab"):
                osc = win.osc_tab
                # If Hantek scope is not connected yet, connect it first!
                if not osc.driver or not osc.driver.is_connected():
                    idx = osc.conn_panel.plugin_combo.findText("Hantek DSO2D15")
                    if idx >= 0:
                        osc.conn_panel.plugin_combo.blockSignals(True)
                        osc.conn_panel.plugin_combo.setCurrentIndex(idx)
                        osc.conn_panel.plugin_combo.blockSignals(False)
                        
                        osc_params = osc.conn_panel.get_connection_params()
                        osc.conn_panel.led.set_state(osc.conn_panel.led.BUSY)
                        osc.conn_panel.lbl_status.setText("Conectando...")
                        
                        # Instantiate and connect oscilloscope
                        osc.driver = osc.conn_panel.plugin_combo.itemData(idx)()
                        success_osc = osc.driver.connect(**osc_params)
                        if success_osc and osc.driver.is_connected():
                            osc.conn_panel.set_connected_state(True)
                            osc.statusbar_msg(f"Osciloscopio conectado: {osc.driver.identify()}")
                            osc._apply_all_settings()
                            osc.chk_auto_refresh.setChecked(True)
                        else:
                            osc.driver = None
                            osc.conn_panel.set_connected_state(False, error=True, msg="Fallo conexión")
                            raise ValueError("No se pudo conectar el osciloscopio Hantek integrado")
                
                # Get the shared generator driver
                self.driver = osc.driver.get_generator()
                success = True
            else:
                success = self.driver.connect(**params)
                
            if success and self.driver.is_connected():
                self.conn_panel.set_connected_state(True)
                self.statusbar_msg(f"Generador conectado: {self.driver.identify()}")
                self._repopulate_waveforms()
                self._apply_all_settings()
            else:
                self.driver = None
                self.conn_panel.set_connected_state(False, error=True, msg="Fallo conexión")
        except Exception as e:
            self.driver = None
            self.conn_panel.set_connected_state(False, error=True, msg=f"Error: {str(e)[:20]}")
            
    def _do_disconnect(self):
        if self.driver:
            self.driver.disconnect()
            self.driver = None
            self._repopulate_waveforms()

    def _repopulate_waveforms(self):
        # Determine waveforms to show
        supported_waves = []
        if self.driver and self.driver.is_connected():
            try:
                supported_waves = self.driver.get_supported_waveforms()
            except Exception as e:
                print(f"Error querying supported waveforms: {e}")
                
        if not supported_waves:
            # Feeltech (default)
            supported_waves = [
                'Senoidal', 'Cuadrada', 'Pulso', 'Triangular', 'Sierra', 'Sierra Neg.', 'Salida DC',
                'Preset 1', 'Preset 2', 'Preset 3', 'Preset 4', 'Preset 5', 'Preset 6', 'Preset 7',
                'Preset 8', 'Preset 9', 'Preset 10', 'Arbitraria 1', 'Arbitraria 2', 'Arbitraria 3', 'Arbitraria 4'
            ]
            
        # Map waveform names to SVG icons
        icon_map = {
            'Senoidal': 'sine_wave',
            'Cuadrada': 'square_wave',
            'Pulso': 'pulse_wave',
            'Triangular': 'triangle_wave',
            'Sierra': 'triangle_wave',
            'Sierra Neg.': 'triangle_wave',
            'Salida DC': 'dc_wave',
            'DC': 'dc_wave',
            'Ruido': 'arbitrary_wave',
            'Arbitraria': 'arbitrary_wave'
        }
        
        # Hide CH2 panel if generator only supports 1 channel
        num_ch = 2
        if self.driver and self.driver.is_connected():
            num_ch = getattr(self.driver, "num_channels", 2)
            
        if num_ch == 1:
            self.ch2_panel.setVisible(False)
        else:
            self.ch2_panel.setVisible(True)
            
        for ch in range(1, num_ch + 1):
            c = self.channels[ch]
            cb = c['cb_waveform']
            
            # Save current selection
            current_text = cb.currentText()
            
            cb.blockSignals(True)
            cb.clear()
            
            for name in supported_waves:
                # Find matching icon
                icon_name = 'arbitrary_wave' # fallback
                for key, val in icon_map.items():
                    if key in name:
                        icon_name = val
                        break
                icon = SvgIcons.get_icon(icon_name, '#e94560')
                cb.addItem(icon, name, name)
                
            # Restore selection if still available
            index = cb.findText(current_text)
            if index >= 0:
                cb.setCurrentIndex(index)
            else:
                cb.setCurrentIndex(0)
            cb.blockSignals(False)
            
    def _apply_all_settings(self):
        num_ch = 2
        if self.driver and self.driver.is_connected():
            num_ch = getattr(self.driver, "num_channels", 2)
            
        for ch in range(1, num_ch + 1):
            c = self.channels[ch]
            
            # Waveform
            w_type = c['cb_waveform'].currentText()
            self._set_waveform(ch, w_type)
            
            # Freq
            self._update_frequency(ch)
            
            # Amplitude/Offset/Duty
            self._set_amplitude(ch, c['sb_amp'].value())
            self._set_offset(ch, c['sb_offset'].value())
            self._set_duty_cycle(ch, c['sb_duty'].value())
            
            # Phase
            if ch == 2 and c['sb_phase']:
                self._set_phase(ch, c['sb_phase'].value())
                
            # Output
            self._set_output(ch, c['btn_output'].isChecked())
            
    def _set_waveform(self, ch: int, wave_type: str):
        c = self.channels[ch]
        c['cb_waveform'].blockSignals(True)
        index = c['cb_waveform'].findText(wave_type)
        if index >= 0:
            c['cb_waveform'].setCurrentIndex(index)
        c['cb_waveform'].blockSignals(False)
            
        if self.driver and self.driver.is_connected():
            try:
                self.driver.set_waveform(ch, wave_type)
            except Exception as e:
                print(f"Error set_waveform: {e}")
                
    def _update_frequency(self, ch: int):
        c = self.channels[ch]
        val = c['sb_freq'].value()
        unit = c['cb_unit'].currentText()
        
        factor = 1.0
        if unit == "kHz":
            factor = 1e3
        elif unit == "MHz":
            factor = 1e6
            
        freq_hz = val * factor
        
        dial_val = int(val) % 100
        c['dial'].blockSignals(True)
        c['dial'].setValue(dial_val)
        c['dial'].blockSignals(False)
        
        if self.driver and self.driver.is_connected():
            try:
                self.driver.set_frequency(ch, freq_hz)
            except Exception as e:
                print(f"Error set_frequency: {e}")
                
    def _on_dial_changed(self, ch: int, val: int):
        c = self.channels[ch]
        current_freq = c['sb_freq'].value()
        new_freq = int(current_freq / 100) * 100 + val
        c['sb_freq'].blockSignals(True)
        c['sb_freq'].setValue(new_freq)
        c['sb_freq'].blockSignals(False)
        self._update_frequency(ch)
        
    def _set_amplitude(self, ch: int, val: float):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.set_amplitude(ch, val)
            except Exception as e:
                print(f"Error set_amplitude: {e}")
                
    def _set_offset(self, ch: int, val: float):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.set_offset(ch, val)
            except Exception as e:
                print(f"Error set_offset: {e}")
                
    def _set_duty_cycle(self, ch: int, val: float):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.set_duty_cycle(ch, val)
            except Exception as e:
                print(f"Error set_duty_cycle: {e}")
                
    def _set_phase(self, ch: int, val: int):
        if self.driver and self.driver.is_connected():
            try:
                self.driver.set_phase(ch, val)
            except Exception as e:
                print(f"Error set_phase: {e}")
                
    def _set_output(self, ch: int, checked: bool):
        c = self.channels[ch]
        c['btn_output'].blockSignals(True)
        c['btn_output'].setChecked(checked)
        c['btn_output'].setText("Salida ON" if checked else "Salida OFF")
        c['btn_output'].blockSignals(False)
        if self.driver and self.driver.is_connected():
            try:
                self.driver.set_output(ch, checked)
            except Exception as e:
                print(f"Error set_output: {e}")
                
    def statusbar_msg(self, msg):
        win = self.window()
        if win and hasattr(win, "statusbar"):
            win.statusbar.showMessage(msg, 5000)
