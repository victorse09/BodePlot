import socket
import time
import numpy as np
from app.plugins.oscilloscopes.base_oscilloscope import BaseOscilloscope

class RigolDHO804Driver(BaseOscilloscope):
    name = "Rigol DHO804"
    connection_type = "lan"
    description = "Driver SCPI por LAN nativo (Socket) para osciloscopios Rigol serie DHO800/900"
    num_channels = 4
    
    def __init__(self):
        self.socket = None
        self._connected = False
        self.ip_address = ""
        self.port = 5555
        
    def get_connection_params(self) -> dict:
        return {
            "ip_address": "192.168.1.84",
            "port": 5555
        }
        
    def connect(self, **kwargs) -> bool:
        try:
            self.ip_address = kwargs.get("ip_address", "192.168.1.84")
            self.port = int(kwargs.get("port", 5555))
            
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(5.0) # 5 seconds timeout
            self.socket.connect((self.ip_address, self.port))
            
            # Flush any initial buffer
            try:
                self.socket.settimeout(0.5)
                self.socket.recv(1024)
            except:
                pass
            self.socket.settimeout(5.0)
            
            self._connected = True
            # Verify IDN
            idn = self.identify()
            if idn:
                print(f"Rigol DHO804 conectado exitosamente: {idn}")
                return True
            else:
                self.disconnect()
                return False
        except Exception as e:
            print(f"Error connect Rigol socket: {e}")
            self.disconnect()
            return False
            
    def disconnect(self) -> None:
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.socket = None
        self._connected = False
        
    def is_connected(self) -> bool:
        return self._connected and self.socket is not None
        
    def write(self, cmd: str):
        if not self.is_connected():
            return
        try:
            self.socket.sendall((cmd + "\n").encode("utf-8"))
            # Small delay to prevent command flooding on scope buffer
            time.sleep(0.01)
        except Exception as e:
            print(f"Socket write error for cmd '{cmd}': {e}")
            self._connected = False
            
    def query(self, cmd: str) -> str:
        if not self.is_connected():
            return ""
        try:
            self.write(cmd)
            response = b""
            # Read until newline \n
            while not response.endswith(b"\n"):
                chunk = self.socket.recv(4096)
                if not chunk:
                    break
                response += chunk
            return response.decode("utf-8").strip()
        except Exception as e:
            print(f"Socket query error for cmd '{cmd}': {e}")
            self._connected = False
            return ""
            
    def read_tmc_block(self) -> bytes:
        if not self.is_connected():
            return b""
        try:
            # Read header first
            header = b""
            while len(header) < 2:
                char = self.socket.recv(1)
                if not char:
                    return b""
                header += char
                
            if header[0] != ord('#'):
                return b""
                
            n_digits = int(chr(header[1]))
            length_bytes = b""
            while len(length_bytes) < n_digits:
                char = self.socket.recv(1)
                if not char:
                    return b""
                length_bytes += char
                
            data_length = int(length_bytes.decode('ascii'))
            
            # Read exactly data_length bytes
            data = b""
            while len(data) < data_length:
                chunk = self.socket.recv(min(4096, data_length - len(data)))
                if not chunk:
                    break
                data += chunk
                
            # Read trailing newline if any
            try:
                self.socket.settimeout(0.1)
                self.socket.recv(1)
            except:
                pass
            finally:
                self.socket.settimeout(5.0)
                
            return data
        except Exception as e:
            print(f"Socket TMC block read error: {e}")
            self._connected = False
            return b""
            
    def identify(self) -> str:
        return self.query("*IDN?")
        
    # Acquisition controls
    def run(self):
        self.write(":RUN")
        
    def stop(self):
        self.write(":STOP")
        
    def single(self):
        self.write(":SINGle")
        
    def force_trigger(self):
        self.write(":TFORce")
        
    def auto_trigger(self):
        self.write(":TRIGger:SWEep AUTO")
        
    # Channel configuration
    def set_channel_enabled(self, ch: int, enabled: bool):
        val = "ON" if enabled else "OFF"
        self.write(f":CHANnel{ch}:DISPlay {val}")
        
    def set_channel_scale(self, ch: int, v_per_div: float):
        self.write(f":CHANnel{ch}:SCALe {v_per_div}")
        
    def set_channel_offset(self, ch: int, volts: float):
        self.write(f":CHANnel{ch}:OFFSet {volts}")
        
    def set_channel_coupling(self, ch: int, coupling: str):
        # coupling = "DC", "AC" or "GND"
        self.write(f":CHANnel{ch}:COUPling {coupling}")
        
    def set_channel_probe(self, ch: int, ratio: float):
        self.write(f":CHANnel{ch}:PROBe {ratio}")
        
    def set_channel_bw_limit(self, ch: int, limit: bool):
        val = "20M" if limit else "OFF"
        self.write(f":CHANnel{ch}:BWLimit {val}")
        
    # Timebase
    def set_timebase(self, sec_per_div: float):
        self.write(f":TIMebase:MAIN:SCALe {sec_per_div}")
        
    def set_timebase_offset(self, sec: float):
        self.write(f":TIMebase:MAIN:OFFSet {sec}")
        
    # Trigger
    def set_trigger_source(self, source):
        if isinstance(source, int):
            src_str = f"CHANnel{source}"
        else:
            src_str = str(source)
            if src_str.isdigit():
                src_str = f"CHANnel{src_str}"
        self.write(f":TRIGger:EDGe:SOURce {src_str}")
        
    def set_trigger_level(self, volts: float):
        self.write(f":TRIGger:EDGe:LEVel {volts}")
        
    def set_trigger_slope(self, slope: str):
        mapping = {"Subida": "POSitive", "Bajada": "NEGative", "Ambos": "EITHer",
                   "POSitive": "POSitive", "NEGative": "NEGative", "EITHer": "EITHer"}
        scpi_slope = mapping.get(slope, "POSitive")
        self.write(f":TRIGger:EDGe:SLOPe {scpi_slope}")
        
    def set_trigger_mode(self, mode: str):
        # mode = "AUTO", "NORMal" or "SINGle"
        self.write(f":TRIGger:MODE {mode}")
        
    # Measurements
    def measure(self, ch: int, measurement_type: str) -> float:
        if not self.is_connected():
            return 0.0
        try:
            # Enable measurement item
            self.write(f":MEASure:ITEM {measurement_type},CHANnel{ch}")
            # Read value
            res = self.query(f":MEASure:ITEM? {measurement_type},CHANnel{ch}")
            return float(res)
        except Exception as e:
            print(f"Error measuring {measurement_type} on CH{ch}: {e}")
            return 0.0
            
    def get_waveform(self, ch: int) -> tuple[np.ndarray, np.ndarray]:
        if not self.is_connected():
            return np.array([]), np.array([])
            
        try:
            self.write(f":WAVeform:SOURce CHANnel{ch}")
            self.write(":WAVeform:MODE NORMal")
            self.write(":WAVeform:FORMat BYTE")
            
            # Get preamble data to interpret binary values
            preamble = self.query(":WAVeform:PREamble?")
            parts = preamble.split(',')
            if len(parts) < 10:
                return np.array([]), np.array([])
                
            points = int(parts[2])
            xinc = float(parts[4])
            xorig = float(parts[5])
            yinc = float(parts[7])
            yorig = float(parts[8])
            yref = float(parts[9])
            
            # Request data
            self.write(":WAVeform:DATA?")
            actual_data = self.read_tmc_block()
            
            if len(actual_data) == 0:
                return np.array([]), np.array([])
                
            # Convert to numpy array of unsigned 8-bit bytes
            bytes_data = np.frombuffer(actual_data, dtype=np.uint8)
            
            # Calculate actual voltage and time arrays
            voltages = (bytes_data - yref) * yinc + yorig
            times = np.arange(len(voltages)) * xinc + xorig
            
            return times, voltages
            
        except Exception as e:
            print(f"Error getting waveform CH{ch}: {e}")
            return np.array([]), np.array([])
            
    def get_screenshot(self) -> bytes:
        if not self.is_connected(): return b''
        try:
            self.write(":DISPlay:DATA?")
            return self.read_tmc_block()
        except Exception as e:
            print(f"Screenshot error: {e}")
            return b''
