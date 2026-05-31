from abc import ABC, abstractmethod

class InstrumentPlugin(ABC):
    name: str = "Base Plugin"
    instrument_type: str = "unknown"  # 'generator' or 'oscilloscope'
    connection_type: str = "unknown"  # 'serial', 'lan', 'usb'
    description: str = ""
    
    @abstractmethod
    def connect(self, **kwargs) -> bool:
        pass
        
    @abstractmethod
    def disconnect(self) -> None:
        pass
        
    @abstractmethod
    def is_connected(self) -> bool:
        pass
        
    @abstractmethod
    def identify(self) -> str:
        pass
        
    @abstractmethod
    def get_connection_params(self) -> dict:
        """Returns expected connection parameters for this plugin"""
        pass
