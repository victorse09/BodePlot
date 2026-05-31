import time
from app.plugins.generators.base_generator import BaseGenerator


class HantekAWGDriver(BaseGenerator):
    name = "Hantek AWG Integrado"
    connection_type = "usb"
    description = "Driver para el generador AWG integrado del Hantek DSO2D15"
    num_channels = 1

    WAVEFORMS = {
        "Senoidal": "SINE",
        "Triangular": "RAMP",
        "Cuadrada": "SQUare",
        "Pulso": "PULSe",
        "Ruido": "NOISe",
        "DC": "DC",
        "Arbitraria": "ARBitrary",
    }

    def __init__(self):
        self.inst = None
        self._connected = False
        self._lock = None  # Shared from oscilloscope driver

    def get_connection_params(self) -> dict:
        return {}  # Shared connection

    def connect(self, **kwargs) -> bool:
        return self._connected

    def disconnect(self) -> None:
        pass  # Managed by oscilloscope plugin

    def is_connected(self) -> bool:
        return self._connected and self.inst is not None

    def identify(self) -> str:
        return "Hantek Built-in AWG"

    def get_supported_waveforms(self) -> list[str]:
        return list(self.WAVEFORMS.keys())

    def _safe_write(self, cmd: str):
        """Write a SCPI command using the shared lock."""
        if not self.inst:
            return
        try:
            if self._lock:
                with self._lock:
                    self.inst.write(cmd)
                    time.sleep(0.02)
            else:
                self.inst.write(cmd)
                time.sleep(0.02)
        except Exception as e:
            print(f"Hantek AWG write error ({cmd}): {e}")

    def set_frequency(self, channel: int, hz: float):
        if self.is_connected():
            self._safe_write(f":SOURce:FREQuency {hz}")

    def set_amplitude(self, channel: int, volts: float):
        if self.is_connected():
            self._safe_write(f":SOURce:VOLTage {volts}")

    def set_waveform(self, channel: int, waveform: str):
        if self.is_connected() and waveform in self.WAVEFORMS:
            self._safe_write(f":SOURce:FUNCtion {self.WAVEFORMS[waveform]}")

    def set_offset(self, channel: int, volts: float):
        if self.is_connected():
            self._safe_write(f":SOURce:VOLTage:OFFSet {volts}")

    def set_duty_cycle(self, channel: int, percent: float):
        pass  # Not supported directly via SCPI on Hantek

    def set_output(self, channel: int, enabled: bool):
        val = "ON" if enabled else "OFF"
        if self.is_connected():
            self._safe_write(f":OUTPut {val}")

    def set_phase(self, channel: int, degrees: float):
        pass  # Single channel AWG, no phase

    def supports_sweep(self) -> bool:
        return False

    def supports_arbitrary(self) -> bool:
        return False
