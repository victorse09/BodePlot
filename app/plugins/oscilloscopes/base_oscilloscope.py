from abc import abstractmethod
import numpy as np
from app.plugins.plugin_base import InstrumentPlugin

class BaseOscilloscope(InstrumentPlugin):
    instrument_type = "oscilloscope"
    num_channels = 2
    
    @abstractmethod
    def run(self):
        pass
        
    @abstractmethod
    def stop(self):
        pass
        
    @abstractmethod
    def single(self):
        pass
        
    @abstractmethod
    def force_trigger(self):
        pass
        
    @abstractmethod
    def auto_trigger(self):
        pass
        
    # Channel configuration
    @abstractmethod
    def set_channel_enabled(self, ch: int, enabled: bool):
        pass
        
    @abstractmethod
    def set_channel_scale(self, ch: int, v_per_div: float):
        pass
        
    @abstractmethod
    def set_channel_offset(self, ch: int, volts: float):
        pass
        
    @abstractmethod
    def set_channel_coupling(self, ch: int, coupling: str):
        pass
        
    @abstractmethod
    def set_channel_probe(self, ch: int, ratio: int):
        pass
        
    @abstractmethod
    def set_channel_bw_limit(self, ch: int, limit: bool):
        pass
        
    # Timebase
    @abstractmethod
    def set_timebase(self, sec_per_div: float):
        pass
        
    @abstractmethod
    def set_timebase_offset(self, sec: float):
        pass
        
    # Trigger
    @abstractmethod
    def set_trigger_source(self, source: str):
        pass
        
    @abstractmethod
    def set_trigger_level(self, volts: float):
        pass
        
    @abstractmethod
    def set_trigger_slope(self, slope: str):
        pass
        
    @abstractmethod
    def set_trigger_mode(self, mode: str):
        pass
        
    # Data Acquisition
    @abstractmethod
    def get_waveform(self, ch: int) -> tuple[np.ndarray, np.ndarray]:
        """Returns tuple of (time_array, voltage_array)"""
        pass
        
    @abstractmethod
    def measure(self, ch: int, measurement_type: str) -> float:
        """Returns the measured value (e.g., 'VPP', 'FREQuency')"""
        pass
        
    @abstractmethod
    def get_screenshot(self) -> bytes:
        """Returns image bytes (BMP/PNG)"""
        pass
        
    # For scopes with built-in AWG
    def has_generator(self) -> bool:
        return False
        
    def get_generator(self):
        return None
