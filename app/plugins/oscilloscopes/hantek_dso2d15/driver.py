import pyvisa
import numpy as np
import threading
import time
from app.plugins.oscilloscopes.base_oscilloscope import BaseOscilloscope


class HantekDSO2D15Driver(BaseOscilloscope):
    name = "Hantek DSO2D15"
    connection_type = "usb"
    description = "Driver SCPI por USBTMC para osciloscopio Hantek DSO2D15"
    num_channels = 2

    def __init__(self):
        self.rm = None
        self.inst = None
        self._connected = False
        self._awg_driver = None
        self._lock = threading.Lock()  # Serialize ALL VISA I/O on this shared USB bus
        self.channel_scales = {1: 1.0, 2: 1.0}
        self.channel_offsets = {1: 0.0, 2: 0.0}
        self.timebase_scale = 1e-3

    def get_connection_params(self) -> dict:
        return {
            "visa_resource": "USB0::1183::20574::CN2053029000828::0::INSTR"
        }

    def connect(self, **kwargs) -> bool:
        try:
            resource = kwargs.get("visa_resource", "")
            if not resource or resource.strip() in [
                "USB0::0x04B4::0xFD10::INSTR",
                "USB0::0x049F::0x505E::INSTR",
            ]:
                self.rm = pyvisa.ResourceManager("@py")
                resources = self.rm.list_resources()
                for res in resources:
                    res_lower = res.lower()
                    is_hantek = (
                        "0x04b4" in res_lower and "0xfd10" in res_lower
                    ) or ("1204" in res_lower and "64784" in res_lower)
                    is_compaq = (
                        "0x049f" in res_lower and "0x505e" in res_lower
                    ) or ("1183" in res_lower and "20574" in res_lower)
                    if is_hantek or is_compaq:
                        resource = res
                        break

            if not resource:
                raise ValueError("No se encontró dispositivo Hantek USBTMC")

            if not self.rm:
                self.rm = pyvisa.ResourceManager("@py")

            self.inst = self.rm.open_resource(resource)
            # USBTMC: Do NOT set read/write termination — raw binary protocol
            self.inst.read_termination = None
            self.inst.write_termination = "\n"
            self.inst.timeout = 5000  # 5 s as recommended by protocol docs

            # Verify identity
            idn = self._query("*IDN?")
            print(f"Hantek conectado: {idn}")

            # Cache initial settings
            try:
                self.channel_scales[1] = float(self._query(":CHANnel1:RANGe?"))
                self.channel_scales[2] = float(self._query(":CHANnel2:RANGe?"))
                self.channel_offsets[1] = float(self._query(":CHANnel1:OFFSet?"))
                self.channel_offsets[2] = float(self._query(":CHANnel2:OFFSet?"))
                self.timebase_scale = float(self._query(":TIMebase:SCALe?"))
            except Exception as e:
                print(f"Warning: Error reading initial Hantek settings: {e}")

            self._connected = True
            return True
        except Exception as e:
            print(f"Error connect Hantek: {e}")
            self._connected = False
            return False

    def _query(self, cmd: str) -> str:
        """Send a SCPI query and read the string response.
        
        Uses read_raw() with no read_termination so we never hang waiting
        for a newline the Hantek may not send.
        """
        if not self.inst:
            raise ValueError("Instrumento no conectado")
        with self._lock:
            self.inst.write(cmd)
            # Small delay to let firmware prepare response
            time.sleep(0.05)
            raw = self.inst.read_raw()
            return raw.decode("ascii", errors="replace").strip()

    def _safe_write(self, cmd: str):
        """Write a SCPI command with lock and error handling."""
        if not self.inst:
            return
        try:
            with self._lock:
                self.inst.write(cmd)
                # Small inter-command delay for USBTMC stability
                time.sleep(0.02)
        except Exception as e:
            print(f"Hantek write error ({cmd}): {e}")

    def disconnect(self) -> None:
        with self._lock:
            if self.inst:
                try:
                    self.inst.close()
                except Exception:
                    pass
            if self.rm:
                try:
                    self.rm.close()
                except Exception:
                    pass
        self._connected = False
        self.inst = None
        self._awg_driver = None

    def is_connected(self) -> bool:
        return self._connected and self.inst is not None

    def identify(self) -> str:
        if not self.is_connected():
            return ""
        try:
            return self._query("*IDN?")
        except Exception:
            return "Hantek DSO2D15 (Error)"

    # ──────────────────── Acquisition controls ────────────────────

    def run(self):
        if self.is_connected():
            self._safe_write(":RUN")

    def stop(self):
        if self.is_connected():
            self._safe_write(":STOP")

    def single(self):
        if self.is_connected():
            self._safe_write(":TRIGger:SWEep SINGle")
            self._safe_write(":RUN")

    def force_trigger(self):
        if self.is_connected():
            self._safe_write(":TRIGger:FORCe")

    def auto_trigger(self):
        if self.is_connected():
            self._safe_write(":TRIGger:SWEep AUTO")

    # ──────────────────── Channel configuration ────────────────────

    def set_channel_enabled(self, ch: int, enabled: bool):
        val = "ON" if enabled else "OFF"
        if self.is_connected():
            self._safe_write(f":CHANnel{ch}:DISPlay {val}")

    def set_channel_scale(self, ch: int, v_per_div: float):
        if self.is_connected():
            self._safe_write(f":CHANnel{ch}:RANGe {v_per_div}")
            self.channel_scales[ch] = v_per_div

    def set_channel_offset(self, ch: int, volts: float):
        if self.is_connected():
            self._safe_write(f":CHANnel{ch}:OFFSet {volts}")
            self.channel_offsets[ch] = volts

    def set_channel_coupling(self, ch: int, coupling: str):
        if self.is_connected():
            self._safe_write(f":CHANnel{ch}:COUPling {coupling}")

    def set_channel_probe(self, ch: int, ratio: int):
        pass  # Hantek handles probe ratio via front panel

    def set_channel_bw_limit(self, ch: int, limit: bool):
        val = "ON" if limit else "OFF"
        if self.is_connected():
            self._safe_write(f":CHANnel{ch}:BWLimit {val}")

    # ──────────────────── Timebase ────────────────────

    def set_timebase(self, sec_per_div: float):
        if self.is_connected():
            self._safe_write(f":TIMebase:SCALe {sec_per_div}")
            self.timebase_scale = sec_per_div

    def set_timebase_offset(self, sec: float):
        if self.is_connected():
            self._safe_write(f":TIMebase:POSition {sec}")

    # ──────────────────── Trigger ────────────────────

    def set_trigger_source(self, source):
        if self.is_connected():
            if isinstance(source, int):
                source = f"CHAN{source}"
            self._safe_write(f":TRIGger:EDGe:SOURce {source}")

    def set_trigger_level(self, volts: float):
        if self.is_connected():
            self._safe_write(f":TRIGger:EDGe:LEVel {volts}")

    def set_trigger_slope(self, slope: str):
        mapping = {"Subida": "POSitive", "Bajada": "NEGative", "Ambos": "EITHER"}
        scpi_slope = mapping.get(slope, slope)  # Pass through if already SCPI
        if self.is_connected():
            self._safe_write(f":TRIGger:EDGe:SLOPe {scpi_slope}")

    def set_trigger_mode(self, mode: str):
        pass

    # ──────────────────── Measurements ────────────────────

    def measure(self, ch: int, measurement_type: str) -> float:
        """Query a SCPI measurement. This is SLOW on the Hantek — prefer
        mathematical measurement from get_waveform() data instead."""
        if not self.is_connected():
            return 0.0
        try:
            self._safe_write(f":MEASure:CHANnel{ch}:ITEM {measurement_type}")
            time.sleep(0.1)
            res = self._query(f":MEASure:CHANnel{ch}:ITEM? {measurement_type}")
            return float(res)
        except Exception as e:
            print(f"Error measuring {measurement_type} on CH{ch}: {e}")
            return 0.0

    # ──────────────────── Waveform data ────────────────────

    def get_waveform(self, ch: int) -> tuple[np.ndarray, np.ndarray]:
        """Convenience method for a single channel."""
        return self.get_waveforms([ch]).get(ch, (np.array([]), np.array([])))

    def get_waveforms(self, channels: list[int]) -> dict[int, tuple[np.ndarray, np.ndarray]]:
        """Read waveform data for multiple channels using a single :STOP/:RUN cycle.
        This ensures perfectly synchronized buffers for phase calculations and avoids
        partial buffer reads."""
        results = {}
        if not self.is_connected():
            return {ch: (np.array([]), np.array([])) for ch in channels}
        
        try:
            with self._lock:
                # Stop acquisition to get a stable, synchronized buffer for all channels
                self.inst.write(":STOP")
                time.sleep(0.05)

                for ch in channels:
                    self.inst.write(f":WAVeform:SOURce CHANnel{ch}")
                    time.sleep(0.02)
                    self.inst.write(":WAVeform:FORMat BYTE")
                    time.sleep(0.02)

                    # Request data (DATA:ALL? is required for firmware 3.0.0+ to prevent timeouts)
                    self.inst.write(":WAVeform:DATA:ALL?")
                    time.sleep(0.05)

                    raw = self.inst.read_raw()
                    results[ch] = self._parse_binary_waveform(raw, ch)

                # Restart acquisition
                self.inst.write(":RUN")

            return results
        except Exception as e:
            print(f"Error getting waveforms {channels}: {e}")
            return {ch: (np.array([]), np.array([])) for ch in channels}

    def _parse_binary_waveform(self, raw: bytes, ch: int) -> tuple[np.ndarray, np.ndarray]:

            if not raw or len(raw) < 10:
                return np.array([]), np.array([])

            # Parse IEEE 488.2 definite-length block header: #NXXXXXXXXX
            # Find the '#' character
            hash_idx = raw.find(b"#")
            if hash_idx < 0:
                # No header — try treating entire response as data
                data_bytes = raw
            else:
                n_digits = int(chr(raw[hash_idx + 1]))
                if n_digits > 0:
                    data_len = int(raw[hash_idx + 2 : hash_idx + 2 + n_digits])
                    data_start = hash_idx + 2 + n_digits
                    data_bytes = raw[data_start : data_start + data_len]
                else:
                    # Indefinite length block
                    data_start = hash_idx + 2
                    data_bytes = raw[data_start:]
                    # Strip trailing newline if present
                    if data_bytes and data_bytes[-1:] == b"\n":
                        data_bytes = data_bytes[:-1]

            bytes_data = np.frombuffer(data_bytes, dtype=np.uint8)

            if len(bytes_data) == 0:
                return np.array([]), np.array([])

            range_val = self.channel_scales.get(ch, 1.0)
            offset_val = self.channel_offsets.get(ch, 0.0)
            timebase_val = self.timebase_scale

            # Conversion: 128 is center, 25 levels per division, 8 vertical divisions
            voltages = (
                (bytes_data.astype(np.float32) - 128.0) / 25.0
            ) * range_val - offset_val

            # X axis: 14 horizontal divisions
            points = len(voltages)
            times = np.linspace(0, timebase_val * 14, points)

            return times, voltages

    def get_screenshot(self) -> bytes:
        if not self.is_connected():
            return b""
        try:
            with self._lock:
                self.inst.write(":DISPlay:DATA?")
                time.sleep(0.1)
                raw = self.inst.read_raw()
            # Parse binary header
            hash_idx = raw.find(b"#")
            if hash_idx >= 0:
                n_digits = int(chr(raw[hash_idx + 1]))
                if n_digits > 0:
                    data_len = int(raw[hash_idx + 2 : hash_idx + 2 + n_digits])
                    data_start = hash_idx + 2 + n_digits
                    return bytes(raw[data_start : data_start + data_len])
            return bytes(raw)
        except Exception as e:
            print(f"Error getting screenshot: {e}")
            return b""

    # ──────────────────── Built-in AWG ────────────────────

    def has_generator(self) -> bool:
        return True

    def get_generator(self):
        if not self._awg_driver:
            from app.plugins.generators.hantek_awg.driver import HantekAWGDriver

            self._awg_driver = HantekAWGDriver()
            self._awg_driver.inst = self.inst
            self._awg_driver._connected = True
            self._awg_driver._lock = self._lock  # Share the lock!
        return self._awg_driver
