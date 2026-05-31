import os
import importlib
import inspect
from app.plugins.plugin_base import InstrumentPlugin

class PluginManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(PluginManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
        
    def __init__(self):
        if self._initialized:
            return
            
        self.generators = {}
        self.oscilloscopes = {}
        self._load_plugins()
        self._initialized = True
        
    def _load_plugins(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Load Generators
        gen_dir = os.path.join(base_dir, "generators")
        if os.path.exists(gen_dir):
            for item in os.listdir(gen_dir):
                if os.path.isdir(os.path.join(gen_dir, item)) and not item.startswith("__"):
                    self._load_plugin_module(f"app.plugins.generators.{item}.plugin", "generator")
                    
        # Load Oscilloscopes
        osc_dir = os.path.join(base_dir, "oscilloscopes")
        if os.path.exists(osc_dir):
            for item in os.listdir(osc_dir):
                if os.path.isdir(os.path.join(osc_dir, item)) and not item.startswith("__"):
                    self._load_plugin_module(f"app.plugins.oscilloscopes.{item}.plugin", "oscilloscope")
                    
    def _load_plugin_module(self, module_name, category):
        try:
            module = importlib.import_module(module_name)
            if hasattr(module, "register"):
                plugin_class = module.register()
                if issubclass(plugin_class, InstrumentPlugin):
                    # Store class reference, not instance, so UI can instantiate
                    if category == "generator":
                        self.generators[plugin_class.name] = plugin_class
                    elif category == "oscilloscope":
                        self.oscilloscopes[plugin_class.name] = plugin_class
        except ImportError:
            pass # Module not found or no plugin.py
        except Exception as e:
            print(f"Error loading plugin {module_name}: {e}")
            
    def get_generators(self) -> dict:
        return self.generators
        
    def get_oscilloscopes(self) -> dict:
        return self.oscilloscopes
