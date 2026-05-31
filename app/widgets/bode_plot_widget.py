import numpy as np
from PyQt6.QtWidgets import QVBoxLayout, QWidget
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

def log_formatter(x, pos):
    if x < 1:
        return f"{x:.2g}"
    elif x < 1e3:
        return f"{int(x)}"
    elif x < 1e6:
        val = x / 1e3
        if val == int(val):
            return f"{int(val)}k"
        else:
            return f"{val:.1f}k"
    elif x < 1e9:
        val = x / 1e6
        if val == int(val):
            return f"{int(val)}M"
        else:
            return f"{val:.1f}M"
    else:
        return f"{x:.2g}"

class BodePlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.figure = Figure(facecolor='#06060c', edgecolor='none')
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.toolbar = NavigationToolbar2QT(self.canvas, self)
        
        self.layout.addWidget(self.toolbar)
        self.layout.addWidget(self.canvas)
        
        # Two subplots sharing X axis
        self.ax_mag = self.figure.add_subplot(211)
        self.ax_phase = self.figure.add_subplot(212, sharex=self.ax_mag)
        
        self.freqs = []
        self.mags = []
        self.phases = []
        self.show_3db = False
        self.markers_3db = []
        
        self.mag_line, = self.ax_mag.semilogx([], [], color='#00d2ff', marker='.', markersize=6, linestyle='-', linewidth=1.8, label='Ganancia')
        self.phase_line, = self.ax_phase.semilogx([], [], color='#e91e9c', marker='.', markersize=6, linestyle='-', linewidth=1.8, label='Fase')
        
        self.setup_axes()
        
        self.ax_mag.legend(facecolor='#0d0f1a', labelcolor='#e2e8f0', edgecolor='#1c233d')
        self.ax_phase.legend(facecolor='#0d0f1a', labelcolor='#e2e8f0', edgecolor='#1c233d')
        
        self.figure.tight_layout()
        
    def setup_axes(self):
        for ax in [self.ax_mag, self.ax_phase]:
            ax.set_facecolor('#0d0f1a')
            ax.tick_params(colors='#e2e8f0', which='both', labelsize=9)
            for spine in ax.spines.values():
                spine.set_color('#1c233d')
            ax.grid(True, which="major", color='#4a557a', linestyle='-', linewidth=0.9, alpha=0.8)
            ax.grid(True, which="minor", color='#3a4468', linestyle='-', linewidth=0.5, alpha=0.5)
            
            # Set custom log X formatter
            ax.xaxis.set_major_formatter(FuncFormatter(log_formatter))
            
        self.ax_mag.set_ylabel('Magnitud (dB)', color='#e2e8f0')
        self.ax_phase.set_ylabel('Fase (°)', color='#e2e8f0')
        self.ax_phase.set_xlabel('Frecuencia (Hz)', color='#e2e8f0')
        
    def set_show_3db(self, show: bool):
        self.show_3db = show
        self.update_plot()
        
    def add_point(self, freq: float, mag: float, phase: float):
        self.freqs.append(freq)
        self.mags.append(mag)
        self.phases.append(phase)
        self.update_plot()
        
    def update_plot(self):
        self.mag_line.set_data(self.freqs, self.mags)
        self.phase_line.set_data(self.freqs, self.phases)
        
        self.ax_mag.relim()
        self.ax_mag.autoscale_view()
        self.ax_phase.relim()
        self.ax_phase.autoscale_view()
        
        self._draw_3db()
        self.canvas.draw()
        
    def _draw_3db(self):
        # Clear previous markers
        for item in self.markers_3db:
            try:
                item.remove()
            except:
                pass
        self.markers_3db.clear()
        
        if not self.show_3db or len(self.freqs) < 2:
            return
            
        # Find maximum gain
        max_gain = np.max(self.mags)
        target_gain = max_gain - 3.0
        
        f_3db = None
        phase_3db = None
        for i in range(len(self.mags) - 1):
            g1, g2 = self.mags[i], self.mags[i+1]
            f1, f2 = self.freqs[i], self.freqs[i+1]
            
            # Check if target_gain is bracketed
            if (g1 >= target_gain > g2) or (g1 <= target_gain < g2):
                # Interpolate in log-frequency space
                log_f1, log_f2 = np.log10(f1), np.log10(f2)
                if g2 != g1:
                    log_f = log_f1 + (target_gain - g1) / (g2 - g1) * (log_f2 - log_f1)
                    f_3db = 10**log_f
                    
                    # Interpolate phase at this frequency
                    p1, p2 = self.phases[i], self.phases[i+1]
                    t = (log_f - log_f1) / (log_f2 - log_f1) if log_f2 != log_f1 else 0.0
                    phase_3db = p1 + t * (p2 - p1)
                    break
                    
        if f_3db is not None:
            # Draw horizontal dashed line at target_gain
            h_line = self.ax_mag.axhline(y=target_gain, color='#ffd740', linestyle='--', linewidth=1.2)
            # Draw vertical dashed line at f_3db
            v_line = self.ax_mag.axvline(x=f_3db, color='#ffd740', linestyle='--', linewidth=1.2)
            
            # Draw marker dot on magnitude plot
            marker, = self.ax_mag.plot(f_3db, target_gain, color='#ef4444', marker='o', markersize=8, markeredgecolor='#ffffff', markeredgewidth=1.5)
            
            # Format frequency nicely
            if f_3db >= 1e6:
                f_text = f"{f_3db/1e6:.2f} MHz"
            elif f_3db >= 1e3:
                f_text = f"{f_3db/1e3:.2f} kHz"
            else:
                f_text = f"{f_3db:.1f} Hz"
                
            ann = self.ax_mag.annotate(
                f" -3dB: {f_text} ({target_gain:.1f} dB)",
                xy=(f_3db, target_gain),
                xytext=(15, 10),
                textcoords='offset points',
                color='#ffd740',
                fontweight='bold',
                fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.3", fc="#131625", ec="#1c233d", lw=1, alpha=0.85)
            )
            
            self.markers_3db.extend([h_line, v_line, marker, ann])
            
            if phase_3db is not None:
                # Draw horizontal dashed line at phase_3db on phase plot
                h_line_p = self.ax_phase.axhline(y=phase_3db, color='#ffd740', linestyle='--', linewidth=1.2)
                # Draw vertical dashed line at f_3db on phase plot
                v_line_p = self.ax_phase.axvline(x=f_3db, color='#ffd740', linestyle='--', linewidth=1.2)
                
                # Draw marker dot on phase plot
                marker_p, = self.ax_phase.plot(f_3db, phase_3db, color='#ef4444', marker='o', markersize=8, markeredgecolor='#ffffff', markeredgewidth=1.5)
                
                # Draw phase annotation
                ann_p = self.ax_phase.annotate(
                    f" Fase: {phase_3db:.1f}°",
                    xy=(f_3db, phase_3db),
                    xytext=(15, 10),
                    textcoords='offset points',
                    color='#ffd740',
                    fontweight='bold',
                    fontsize=9.5,
                    bbox=dict(boxstyle="round,pad=0.3", fc="#131625", ec="#1c233d", lw=1, alpha=0.85)
                )
                
                self.markers_3db.extend([h_line_p, v_line_p, marker_p, ann_p])
            
    def clear(self):
        self.freqs.clear()
        self.mags.clear()
        self.phases.clear()
        self.mag_line.set_data([], [])
        self.phase_line.set_data([], [])
        
        for item in self.markers_3db:
            try:
                item.remove()
            except:
                pass
        self.markers_3db.clear()
        self.canvas.draw()
        
    def export_image(self, path: str):
        self.figure.savefig(path, facecolor='#06060c', edgecolor='none', dpi=300)
