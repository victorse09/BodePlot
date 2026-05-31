import sys
from PyQt6.QtWidgets import QApplication
from app.main_window import MainWindow
from app.theme import DarkTheme
from app.plugins.plugin_manager import PluginManager

def main():
    app = QApplication(sys.argv)
    
    # Apply dark theme
    DarkTheme.apply(app)
    
    # Initialize plugin manager (will be uncommented when implemented)
    plugin_manager = PluginManager()
    
    
    # Create and show main window
    window = MainWindow(plugin_manager)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
