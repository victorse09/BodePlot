import numpy as np
from PyQt6.QtWidgets import QVBoxLayout, QWidget
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure

class WaveformDisplay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.figure = Figure(facecolor='#06060c', edgecolor='none')
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.toolbar = NavigationToolbar2QT(self.canvas, self)
        
        self.layout.addWidget(self.toolbar)
        self.layout.addWidget(self.canvas)
        
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor('#0d0f1a')
        self.ax.tick_params(colors='#e2e8f0', which='both', labelsize=9)
        for spine in self.ax.spines.values():
            spine.set_color('#1c233d')
            
        self.ax.set_xlabel('Tiempo (s)', color='#e2e8f0')
        self.ax.set_ylabel('Voltaje (V)', color='#e2e8f0')
        
        # Grid lines: solid and highly visible just like Bode
        self.ax.grid(True, which="major", color='#4a557a', linestyle='-', linewidth=0.9, alpha=0.8)
        self.ax.grid(True, which="minor", color='#3a4468', linestyle='-', linewidth=0.5, alpha=0.5)
        
        # Colors for channels: yellow, cyan, magenta, green
        self.channel_colors = ['#f1c40f', '#00d2ff', '#e91e9c', '#00e676']
        self.lines = {}
        
        self.figure.tight_layout()
        
    def update_waveform(self, channel: int, time_data: np.ndarray, voltage_data: np.ndarray):
        if channel not in self.lines:
            color = self.channel_colors[(channel - 1) % len(self.channel_colors)]
            line, = self.ax.plot([], [], color=color, linewidth=1.5, label=f'CH{channel}')
            self.lines[channel] = line
            self.ax.legend(facecolor='#0d0f1a', labelcolor='#e2e8f0', edgecolor='#1c233d')
            
        self.lines[channel].set_data(time_data, voltage_data)
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas.draw()
        
    def clear(self):
        for line in self.lines.values():
            line.set_data([], [])
        self.canvas.draw()
        
    def set_timebase(self, sec_per_div: float):
        # Optional: Force a specific timebase view (10 divisions total typically)
        pass
        
    def set_voltage_scale(self, channel: int, volts_per_div: float):
        # Optional: Force a specific voltage scale
        pass
