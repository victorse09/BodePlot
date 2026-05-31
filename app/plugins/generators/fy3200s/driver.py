import serial
import threading
import time
import numpy as np
from app.plugins.generators.base_generator import BaseGenerator

class FY3200SDriver(BaseGenerator):
    name = "Feeltech FY3200S"
    connection_type = "serial"
    description = "Driver serial para generador de funciones Feeltech FY3200S (9600 baud)"
    num_channels = 2
    
    WAVEFORMS = {
        'Senoidal': '0',
        'Cuadrada': '1',
        'Pulso': '2',
        'Triangular': '3',
        'Sierra': '4',
        'Sierra Neg.': '5',
        'Salida DC': '6',
        'Preset 1': '7',
        'Preset 2': '8',
        'Preset 3': '9',
        'Preset 4': '10',
        'Preset 5': '11',
        'Preset 6': '12',
        'Preset 7': '13',
        'Preset 8': '14',
        'Preset 9': '15',
        'Preset 10': '16',
        'Arbitraria 1': '17',
        'Arbitraria 2': '18',
        'Arbitraria 3': '19',
        'Arbitraria 4': '20'
    }
    
    def __init__(self):
        self.ser = None
        self.lock = threading.Lock()
        self._connected = False
        
    def get_connection_params(self) -> dict:
        return {
            "port": "/dev/ttyUSB0",
            "baud": 9600,
            "databits": 8,
            "stopbits": 1,
            "parity": "N"
        }
        
    def connect(self, **kwargs) -> bool:
        try:
            port = kwargs.get("port", "/dev/ttyUSB0")
            baud = kwargs.get("baud", 9600)
            
            self.ser = serial.Serial(
                port=port,
                baudrate=baud,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1.0
            )
            self._connected = True
            return True
        except Exception as e:
            print(f"Error connect FY3200S: {e}")
            self._connected = False
            return False
            
    def disconnect(self) -> None:
        if self.ser and self.ser.is_open:
            self.ser.close()
        self._connected = False
        
    def is_connected(self) -> bool:
        return self._connected and self.ser is not None and self.ser.is_open
        
    def identify(self) -> str:
        res = self._send_command("a")
        return res if res else "FY3200S (No response)"
        
    def _send_command(self, cmd: str) -> str:
        if not self.is_connected():
            return ""
        with self.lock:
            try:
                cmd_bytes = (cmd + "\n").encode('ascii')
                self.ser.write(cmd_bytes)
                time.sleep(0.05)
                response = self.ser.readline().decode('ascii').strip()
                return response
            except Exception as e:
                print(f"FY3200S command error: {e}")
                return ""
                
    def _format_freq(self, hz: float) -> str:
        val = int(hz * 100)
        return f"{val:09d}"
        
    def get_supported_waveforms(self) -> list[str]:
        return list(self.WAVEFORMS.keys())
        
    def set_frequency(self, channel: int, hz: float):
        prefix = 'b' if channel == 1 else 'd'
        freq_str = self._format_freq(hz)
        self._send_command(f"{prefix}f{freq_str}")
        
    def set_amplitude(self, channel: int, volts: float):
        prefix = 'b' if channel == 1 else 'd'
        self._send_command(f"{prefix}a{volts:.1f}")
        
    def set_waveform(self, channel: int, waveform: str):
        if waveform in self.WAVEFORMS:
            prefix = 'b' if channel == 1 else 'd'
            self._send_command(f"{prefix}w{self.WAVEFORMS[waveform]}")
            
    def set_offset(self, channel: int, volts: float):
        prefix = 'b' if channel == 1 else 'd'
        self._send_command(f"{prefix}o{volts:.1f}")
        
    def set_duty_cycle(self, channel: int, percent: float):
        prefix = 'b' if channel == 1 else 'd'
        self._send_command(f"{prefix}d{int(percent)}")
        
    def set_output(self, channel: int, enabled: bool):
        prefix = 'b' if channel == 1 else 'd'
        val = '1' if enabled else '0'
        self._send_command(f"{prefix}g{val}")
        
    def set_phase(self, channel: int, degrees: float):
        if channel == 2:
            val = int(degrees) % 360
            self._send_command(f"dp{val:03d}")
            
    def supports_sweep(self) -> bool:
        return True
        
    def start_sweep(self, f_start: float, f_stop: float, time_s: float, mode: str):
        self._send_command(f"bb{self._format_freq(f_start)}")
        self._send_command(f"be{self._format_freq(f_stop)}")
        self._send_command(f"bt{int(time_s):03d}")
        m = '1' if mode.lower() == 'logarítmico' else '0'
        self._send_command(f"bm{m}")
        self._send_command("br1")
        
    def stop_sweep(self):
        self._send_command("br0")
        
    def supports_arbitrary(self) -> bool:
        return True
        
    # Counter / Frequency Meter functions
    def supports_counter(self) -> bool:
        return True
        
    def read_external_frequency(self) -> float:
        res = self._send_command("ce")
        if res and res.startswith("ce"):
            try:
                # Format is 9 digits centesimal Hz
                val = int(res[2:])
                return val / 100.0
            except:
                pass
        return 0.0
        
    def read_external_count(self) -> int:
        res = self._send_command("cc")
        if res and res.startswith("cc"):
            try:
                return int(res[2:])
            except:
                pass
        return 0
        
    def reset_counter(self) -> None:
        self._send_command("bc")
