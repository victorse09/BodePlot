from abc import abstractmethod
from app.plugins.plugin_base import InstrumentPlugin

class BaseGenerator(InstrumentPlugin):
    instrument_type = "generator"
    num_channels = 2
    
    @abstractmethod
    def set_frequency(self, channel: int, hz: float):
        pass
        
    @abstractmethod
    def set_amplitude(self, channel: int, volts: float):
        pass
        
    @abstractmethod
    def set_waveform(self, channel: int, waveform: str):
        pass
        
    @abstractmethod
    def set_offset(self, channel: int, volts: float):
        pass
        
    @abstractmethod
    def set_duty_cycle(self, channel: int, percent: float):
        pass
        
    @abstractmethod
    def set_output(self, channel: int, enabled: bool):
        pass
        
    @abstractmethod
    def set_phase(self, channel: int, degrees: float):
        pass
        
    @abstractmethod
    def get_supported_waveforms(self) -> list[str]:
        pass
        
    # Sweep Support (Optional)
    def supports_sweep(self) -> bool:
        return False
        
    def start_sweep(self, f_start: float, f_stop: float, time_s: float, mode: str):
        pass
        
    def stop_sweep(self):
        pass
        
    # ARB Support (Optional)
    def supports_arbitrary(self) -> bool:
        return False
        
    def upload_arbitrary(self, slot: int, data: list[int]):
        pass
        
    # Counter Support (Optional)
    def supports_counter(self) -> bool:
        return False
        
    def read_external_frequency(self) -> float:
        return 0.0
        
    def read_external_count(self) -> int:
        return 0
        
    def reset_counter(self) -> None:
        pass
