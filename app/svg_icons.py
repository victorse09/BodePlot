from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtCore import QByteArray

class SvgIcons:
    _icons = {
        'generator': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
        'oscilloscope': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M2 12h4l2-4 4 8 2-4h8"/></svg>',
        'bode_plot': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M3 3v18h18"/><path d="M3 15s5-8 10-8 8 5 8 5" stroke="#00d2ff"/><path d="M3 20s5 2 10-2 8-5 8-5" stroke="#e91e9c" stroke-dasharray="4"/></svg>',
        'play': '<svg viewBox="0 0 24 24" fill="{color}"><polygon points="5 3 19 12 5 21 5 3"/></svg>',
        'stop': '<svg viewBox="0 0 24 24" fill="{color}"><rect x="6" y="6" width="12" height="12"/></svg>',
        'pause': '<svg viewBox="0 0 24 24" fill="{color}"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>',
        'save': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>',
        'export': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>',
        'search': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
        'connect': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M8 12a4 4 0 1 0 8 0 4 4 0 1 0-8 0"/><line x1="12" y1="8" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="16"/><line x1="8" y1="12" x2="2" y2="12"/><line x1="22" y1="12" x2="16" y2="12"/></svg>',
        'network': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><rect x="2" y="2" width="20" height="8" rx="2" ry="2"/><rect x="2" y="14" width="20" height="8" rx="2" ry="2"/><line x1="6" y1="6" x2="6.01" y2="6"/><line x1="6" y1="18" x2="6.01" y2="18"/></svg>',
        'serial': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2" ry="2"/><rect x="9" y="9" width="6" height="6"/></svg>',
        'usb': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><circle cx="10" cy="7" r="2"/><circle cx="14" cy="17" r="2"/><circle cx="18" cy="10" r="2"/><path d="M10 9v5h4v-1"/><path d="M14 15v-1h4v-2"/></svg>',
        'sine_wave': '<svg viewBox="0 0 24 24" fill="none" stroke="#00d2ff" stroke-width="2"><path d="M2 12c4-8 8 8 12 0s8-8 8-8"/></svg>',
        'square_wave': '<svg viewBox="0 0 24 24" fill="none" stroke="#e91e9c" stroke-width="2"><path d="M2 12v-6h6v12h6v-12h6v6"/></svg>',
        'triangle_wave': '<svg viewBox="0 0 24 24" fill="none" stroke="#00e676" stroke-width="2"><path d="M2 12l5-8 10 16 5-8"/></svg>',
        'pulse_wave': '<svg viewBox="0 0 24 24" fill="none" stroke="#ffd740" stroke-width="2"><path d="M2 12h4v-8h2v8h12"/></svg>',
        'arbitrary_wave': '<svg viewBox="0 0 24 24" fill="none" stroke="#b388ff" stroke-width="2"><path d="M2 12l2-4 3 6 4-8 3 5 4-4 4 5"/></svg>',
        'dc_wave': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><line x1="2" y1="12" x2="22" y2="12"/></svg>',
        'single': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M5 12h14"/><path d="M12 5l7 7-7 7"/></svg>',
        'autorange': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M3 3v18h18"/><path d="M7 14l4-4 4 4"/></svg>',
        'force_trigger': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>',
        'screenshot': '<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>'
    }

    @classmethod
    def get_icon(cls, name: str, color: str = '#e0e0e0') -> QIcon:
        svg_content = cls._icons.get(name, cls._icons['generator'])
        svg_content = svg_content.replace('{color}', color)
        
        renderer = QSvgRenderer(QByteArray(svg_content.encode('utf-8')))
        pixmap = QPixmap(64, 64)
        pixmap.fill(QColor(0, 0, 0, 0))
        
        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()
        
        return QIcon(pixmap)
