import time
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal

from app.core.phase_calculator import PhaseCalculator


class BodeEngine(QThread):
    point_measured = pyqtSignal(float, float, float)  # freq, gain_db, phase_deg
    progress = pyqtSignal(int)
    status_changed = pyqtSignal(str)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, generator, oscilloscope, params: dict):
        super().__init__()
        self.generator = generator
        self.oscilloscope = oscilloscope
        self.params = params
        self._is_running = True
        self._is_paused = False

    def stop(self):
        self._is_running = False

    def pause(self, pause_state: bool):
        self._is_paused = pause_state

    def _wait_if_paused(self):
        while self._is_paused and self._is_running:
            time.sleep(0.1)

    def run(self):
        try:
            if not self.generator or not self.generator.is_connected():
                self.error.emit("Generador no conectado")
                return

            if not self.oscilloscope or not self.oscilloscope.is_connected():
                self.error.emit("Osciloscopio no conectado")
                return

            f_start = self.params.get("f_start", 10.0)
            f_stop = self.params.get("f_stop", 100000.0)
            pts_decade = self.params.get("points_per_decade", 10)
            amp = self.params.get("amplitude", 2.0)
            ch_in = self.params.get("ch_in", 1)
            ch_out = self.params.get("ch_out", 2)
            phase_method = self.params.get("phase_method", "FFT")

            # Calculate number of points based on decades
            decades = np.log10(f_stop) - np.log10(f_start)
            num_points = int(decades * pts_decade) + 1

            frequencies = np.logspace(np.log10(f_start), np.log10(f_stop), num_points)

            self.status_changed.emit("Configurando generador...")

            # Configure generator — all commands go through _safe_write with lock
            self.generator.set_waveform(1, "Senoidal")
            time.sleep(0.1)
            self.generator.set_amplitude(1, amp)
            time.sleep(0.1)
            self.generator.set_output(1, True)
            time.sleep(0.3)

            # Ensure oscilloscope is in AUTO trigger and running
            self.oscilloscope.auto_trigger()
            time.sleep(0.1)
            self.oscilloscope.run()
            time.sleep(0.1)

            # Enable scope channels
            self.oscilloscope.set_channel_enabled(ch_in, True)
            time.sleep(0.05)
            self.oscilloscope.set_channel_enabled(ch_out, True)
            time.sleep(0.2)

            for i, freq in enumerate(frequencies):
                self._wait_if_paused()
                if not self._is_running:
                    break

                self.status_changed.emit(f"Midiendo {freq:.1f} Hz... ({i+1}/{num_points})")

                # Set frequency
                self.generator.set_frequency(1, freq)

                # Settling time: give the circuit time to stabilize
                settle_time = max(0.3, 10.0 / freq)
                settle_time = min(settle_time, 5.0)  # Cap at 5 seconds
                time.sleep(settle_time)

                # Auto-range timebase: show ~3 cycles across 10 divisions
                time_div = 3.0 / (freq * 10)
                scales = [
                    1e-9, 2e-9, 5e-9, 1e-8, 2e-8, 5e-8, 1e-7, 2e-7, 5e-7,
                    1e-6, 2e-6, 5e-6, 1e-5, 2e-5, 5e-5, 1e-4, 2e-4, 5e-4,
                    1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 5e-2, 1e-1, 2e-1, 5e-1, 1.0,
                ]
                optimal_scale = min(scales, key=lambda x: abs(x - time_div))
                self.oscilloscope.set_timebase(optimal_scale)

                # Wait for scope to acquire with new timebase
                time.sleep(0.5)

                # Measure using waveform data (mathematical, no slow SCPI measurements)
                vpp_in = 0.0
                vpp_out = 0.0
                phase = 0.0

                if phase_method == "Medición de Osciloscopio":
                    # Slow SCPI query fallback — only if user explicitly selects it
                    vpp_in = self.oscilloscope.measure(ch_in, "VPP")
                    time.sleep(0.2)
                    vpp_out = self.oscilloscope.measure(ch_out, "VPP")
                    time.sleep(0.2)
                    phase = self.oscilloscope.measure(ch_in, "RPHase")
                else:
                    # Mathematical VPP & phase from perfectly synchronized raw waveform data
                    waveforms = getattr(self.oscilloscope, "get_waveforms", None)
                    if waveforms:
                        data = waveforms([ch_in, ch_out])
                        t1, v1 = data.get(ch_in, (np.array([]), np.array([])))
                        t2, v2 = data.get(ch_out, (np.array([]), np.array([])))
                    else:
                        # Fallback for drivers that don't support get_waveforms yet
                        t1, v1 = self.oscilloscope.get_waveform(ch_in)
                        time.sleep(0.2)
                        t2, v2 = self.oscilloscope.get_waveform(ch_out)

                    if len(v1) > 0:
                        vpp_in = float(np.max(v1) - np.min(v1))
                    if len(v2) > 0:
                        vpp_out = float(np.max(v2) - np.min(v2))

                    if len(t1) > 1 and len(v1) > 0 and len(v2) > 0:
                        # Defensive trim to prevent any numpy broadcasting errors if channels return slightly different byte counts
                        min_len = min(len(v1), len(v2), len(t1))
                        v1_trim = v1[:min_len]
                        v2_trim = v2[:min_len]
                        t1_trim = t1[:min_len]
                        
                        dt = t1_trim[1] - t1_trim[0]
                        if dt > 0:
                            sample_rate = 1.0 / dt
                            if phase_method == "FFT":
                                phase = PhaseCalculator.fft_phase(
                                    v1_trim, v2_trim, sample_rate, freq
                                )
                            else:
                                phase = PhaseCalculator.crosscorrelation_phase(
                                    v1_trim, v2_trim, sample_rate, freq
                                )

                if vpp_in > 0 and vpp_out > 0:
                    gain_db = 20 * np.log10(vpp_out / vpp_in)
                else:
                    gain_db = -100.0  # Floor

                self.point_measured.emit(freq, gain_db, phase)
                self.progress.emit(int((i + 1) / num_points * 100))

            # Turn off generator output when done
            self.generator.set_output(1, False)
            self.status_changed.emit("Barrido completado")
            self.finished.emit()

        except Exception as e:
            self.error.emit(f"Error en medición: {str(e)}")
            self.finished.emit()
