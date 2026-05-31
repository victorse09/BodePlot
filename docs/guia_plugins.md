# Guía de Desarrollo de Plugins — Bode Plot v1.0

> **Guía completa para desarrolladores que deseen crear nuevos plugins de instrumentos para la aplicación Bode Plot v1.0.**

---

## 📋 Tabla de Contenidos

- [Visión General](#visión-general)
- [Arquitectura de Plugins](#arquitectura-de-plugins)
- [Clases Base Abstractas](#clases-base-abstractas)
- [Crear un Plugin de Generador](#crear-un-plugin-de-generador)
- [Crear un Plugin de Osciloscopio](#crear-un-plugin-de-osciloscopio)
- [Registro del Plugin](#registro-del-plugin)
- [Ejemplo Completo: Plugin Simulador](#ejemplo-completo-plugin-simulador)
- [Estructura de Archivos](#estructura-de-archivos)
- [Testing de Plugins](#testing-de-plugins)
- [Buenas Prácticas](#buenas-prácticas)
- [Referencia de la API](#referencia-de-la-api)

---

## Visión General

Bode Plot v1.0 utiliza una **arquitectura modular basada en plugins** para soportar diferentes instrumentos de laboratorio. Cada instrumento se implementa como un módulo Python independiente que hereda de una clase base abstracta.

### Tipos de Plugins

| Tipo | Clase Base | Ubicación | Descripción |
|---|---|---|---|
| **Generador** | `BaseGenerator` | `app/plugins/generators/` | Control de generadores de funciones |
| **Osciloscopio** | `BaseOscilloscope` | `app/plugins/oscilloscopes/` | Control de osciloscopios |

### Plugins Existentes

| Plugin | Tipo | Instrumento | Carpeta |
|---|---|---|---|
| `fy3200s` | Generador | FeelTech FY3200S | `app/plugins/generators/fy3200s/` |
| `hantek_awg` | Generador | Hantek DSO2D15 AWG | `app/plugins/generators/hantek_awg/` |
| `rigol_dho804` | Osciloscopio | Rigol DHO804 | `app/plugins/oscilloscopes/rigol_dho804/` |
| `hantek_dso2d15` | Osciloscopio | Hantek DSO2D15 | `app/plugins/oscilloscopes/hantek_dso2d15/` |

---

## Arquitectura de Plugins

### Diagrama de Arquitectura

```
┌──────────────────────────────────────────────────────────┐
│                     Bode Plot v1.0                        │
│                                                          │
│  ┌─────────────────────────────────────────────────────┐  │
│  │                   Interfaz GUI (PyQt6)              │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐ │  │
│  │  │ Conexión │ │Generador │ │  Oscilos. │ │  Bode  │ │  │
│  │  └────┬─────┘ └────┬─────┘ └────┬─────┘ └───┬────┘ │  │
│  └───────┼─────────────┼───────────┼────────────┼──────┘  │
│          │             │           │            │          │
│  ┌───────┴─────────────┴───────────┴────────────┴──────┐  │
│  │               Motor de Barrido (Core)               │  │
│  └───────┬─────────────────────────────────────┬───────┘  │
│          │                                     │          │
│  ┌───────┴───────────┐         ┌───────────────┴───────┐  │
│  │   BaseGenerator   │         │   BaseOscilloscope    │  │
│  │    (abstracta)    │         │     (abstracta)       │  │
│  └───────┬───────────┘         └───────────┬───────────┘  │
│          │                                 │              │
│   ┌──────┴──────┐                 ┌────────┴────────┐     │
│   │  fy3200s    │                 │  rigol_dho804   │     │
│   │  hantek_awg │                 │  hantek_dso2d15 │     │
│   └─────────────┘                 └─────────────────┘     │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### Flujo de Detección de Plugins

1. La aplicación escanea los directorios `app/plugins/generators/` y `app/plugins/oscilloscopes/`
2. Para cada subdirectorio, busca un `__init__.py` con una función `register()`
3. Ejecuta `register()` para obtener la información del plugin
4. Registra el plugin en el sistema para que esté disponible en la interfaz

---

## Clases Base Abstractas

### BaseGenerator

La clase `BaseGenerator` define la interfaz que todo plugin de generador debe implementar.

```python
from abc import ABC, abstractmethod
from typing import Optional


class BaseGenerator(ABC):
    """Clase base abstracta para generadores de funciones."""

    # --- Conexión ---

    @abstractmethod
    def connect(self, **kwargs) -> bool:
        """
        Establecer conexión con el instrumento.

        Args:
            **kwargs: Parámetros de conexión específicos del instrumento
                      (port, ip, baudrate, etc.)

        Returns:
            True si la conexión fue exitosa, False en caso contrario.
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Cerrar la conexión con el instrumento."""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Verificar si el instrumento está conectado."""
        pass

    # --- Identificación ---

    @abstractmethod
    def get_id(self) -> str:
        """Obtener la cadena de identificación del instrumento."""
        pass

    # --- Configuración de Señal ---

    @abstractmethod
    def set_frequency(self, channel: int, frequency_hz: float) -> None:
        """
        Configurar la frecuencia de un canal.

        Args:
            channel: Número de canal (1 o 2)
            frequency_hz: Frecuencia en Hz
        """
        pass

    @abstractmethod
    def set_amplitude(self, channel: int, amplitude_vpp: float) -> None:
        """
        Configurar la amplitud de un canal.

        Args:
            channel: Número de canal (1 o 2)
            amplitude_vpp: Amplitud en voltios pico a pico
        """
        pass

    @abstractmethod
    def set_waveform(self, channel: int, waveform: str) -> None:
        """
        Configurar la forma de onda de un canal.

        Args:
            channel: Número de canal (1 o 2)
            waveform: Tipo de onda ('sine', 'square', 'triangle', 'pulse')
        """
        pass

    @abstractmethod
    def set_offset(self, channel: int, offset_v: float) -> None:
        """
        Configurar el offset DC de un canal.

        Args:
            channel: Número de canal (1 o 2)
            offset_v: Offset en voltios
        """
        pass

    @abstractmethod
    def set_output(self, channel: int, enabled: bool) -> None:
        """
        Activar o desactivar la salida de un canal.

        Args:
            channel: Número de canal (1 o 2)
            enabled: True para activar, False para desactivar
        """
        pass

    # --- Métodos opcionales ---

    def set_duty_cycle(self, channel: int, duty_percent: float) -> None:
        """Configurar el ciclo de trabajo (opcional)."""
        raise NotImplementedError("Este generador no soporta ciclo de trabajo")

    def set_phase(self, phase_deg: float) -> None:
        """Configurar la fase entre canales (opcional)."""
        raise NotImplementedError("Este generador no soporta ajuste de fase")
```

### BaseOscilloscope

La clase `BaseOscilloscope` define la interfaz para plugins de osciloscopio.

```python
from abc import ABC, abstractmethod
from typing import Optional, Tuple
import numpy as np


class BaseOscilloscope(ABC):
    """Clase base abstracta para osciloscopios."""

    # --- Conexión ---

    @abstractmethod
    def connect(self, **kwargs) -> bool:
        """
        Establecer conexión con el instrumento.

        Args:
            **kwargs: Parámetros de conexión (ip, port, usb_resource, etc.)

        Returns:
            True si la conexión fue exitosa, False en caso contrario.
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Cerrar la conexión con el instrumento."""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Verificar si el instrumento está conectado."""
        pass

    # --- Identificación ---

    @abstractmethod
    def get_id(self) -> str:
        """Obtener la cadena de identificación del instrumento."""
        pass

    # --- Configuración de Canal ---

    @abstractmethod
    def setup_channel(self, channel: int, scale: float,
                      coupling: str = 'DC', probe: float = 1.0) -> None:
        """
        Configurar un canal del osciloscopio.

        Args:
            channel: Número de canal
            scale: Escala vertical en V/div
            coupling: 'AC', 'DC' o 'GND'
            probe: Factor de sonda (1, 10, 100)
        """
        pass

    # --- Mediciones ---

    @abstractmethod
    def measure_vpp(self, channel: int) -> float:
        """
        Medir voltaje pico a pico.

        Args:
            channel: Número de canal

        Returns:
            Voltaje pico a pico en voltios
        """
        pass

    @abstractmethod
    def measure_frequency(self, channel: int) -> float:
        """
        Medir frecuencia.

        Args:
            channel: Número de canal

        Returns:
            Frecuencia en Hz
        """
        pass

    @abstractmethod
    def measure_vrms(self, channel: int) -> float:
        """
        Medir voltaje RMS.

        Args:
            channel: Número de canal

        Returns:
            Voltaje RMS en voltios
        """
        pass

    # --- Medición Opcional ---

    def measure_phase(self, ch_source: int, ch_reference: int) -> float:
        """
        Medir fase relativa entre dos canales (opcional).

        Args:
            ch_source: Canal fuente
            ch_reference: Canal de referencia

        Returns:
            Fase en grados
        """
        raise NotImplementedError("Este osciloscopio no soporta medición de fase")

    # --- Forma de Onda ---

    def capture_waveform(self, channel: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        Capturar forma de onda completa (opcional).

        Args:
            channel: Número de canal

        Returns:
            (tiempos, voltajes): Arrays de numpy
        """
        raise NotImplementedError("Este osciloscopio no soporta captura de forma de onda")

    # --- Control de Adquisición ---

    @abstractmethod
    def run(self) -> None:
        """Iniciar adquisición continua."""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Detener la adquisición."""
        pass

    # --- Configuración de Timebase ---

    @abstractmethod
    def set_timebase(self, scale_s: float) -> None:
        """
        Configurar la escala de tiempo.

        Args:
            scale_s: Escala de tiempo en segundos/div
        """
        pass
```

---

## Crear un Plugin de Generador

### Paso 1: Crear la carpeta del plugin

```bash
mkdir -p app/plugins/generators/mi_generador/
touch app/plugins/generators/mi_generador/__init__.py
```

### Paso 2: Implementar la clase del driver

Crear el archivo `app/plugins/generators/mi_generador/__init__.py`:

```python
"""
Plugin: Mi Generador de Funciones
Protocolo: <Serial/USB/LAN>
"""

from app.core import BaseGenerator


class MiGeneradorDriver(BaseGenerator):
    """Driver para Mi Generador de Funciones."""

    NAME = "Mi Generador"
    DESCRIPTION = "Driver para el generador de funciones Mi Generador"
    CONNECTION_TYPE = "serial"  # 'serial', 'usb', 'lan'

    def __init__(self):
        self._connected = False
        self._connection = None

    # === Conexión ===

    def connect(self, port: str = '/dev/ttyUSB0', **kwargs) -> bool:
        """Conectar al generador."""
        try:
            import serial
            self._connection = serial.Serial(
                port=port,
                baudrate=9600,
                timeout=1.0
            )
            self._connected = True
            return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            self._connected = False
            return False

    def disconnect(self) -> None:
        """Desconectar del generador."""
        if self._connection:
            self._connection.close()
        self._connected = False

    def is_connected(self) -> bool:
        """Verificar conexión."""
        return self._connected

    # === Identificación ===

    def get_id(self) -> str:
        """Obtener ID del instrumento."""
        # Implementar según el protocolo del instrumento
        return "Mi Generador v1.0"

    # === Configuración ===

    def set_frequency(self, channel: int, frequency_hz: float) -> None:
        """Configurar frecuencia."""
        # Implementar el comando específico del instrumento
        cmd = f"FREQ {channel} {frequency_hz}"
        self._send(cmd)

    def set_amplitude(self, channel: int, amplitude_vpp: float) -> None:
        """Configurar amplitud."""
        cmd = f"AMP {channel} {amplitude_vpp}"
        self._send(cmd)

    def set_waveform(self, channel: int, waveform: str) -> None:
        """Configurar forma de onda."""
        cmd = f"WAVE {channel} {waveform.upper()}"
        self._send(cmd)

    def set_offset(self, channel: int, offset_v: float) -> None:
        """Configurar offset DC."""
        cmd = f"OFFS {channel} {offset_v}"
        self._send(cmd)

    def set_output(self, channel: int, enabled: bool) -> None:
        """Activar/desactivar salida."""
        state = "ON" if enabled else "OFF"
        cmd = f"OUTP {channel} {state}"
        self._send(cmd)

    # === Métodos Internos ===

    def _send(self, cmd: str) -> str:
        """Enviar comando y leer respuesta."""
        if not self._connected:
            raise ConnectionError("No conectado al instrumento")

        self._connection.write(f"{cmd}\n".encode())
        response = self._connection.readline().decode().strip()
        return response


# === Registro del Plugin ===

def register():
    """
    Registrar el plugin en el sistema.

    Returns:
        dict con la información del plugin
    """
    return {
        'name': 'Mi Generador',
        'type': 'generator',
        'class': MiGeneradorDriver,
        'description': 'Driver para el generador Mi Generador',
        'connection_type': 'serial',
        'icon': None,
    }
```

### Paso 3: Verificar el registro

La aplicación detectará automáticamente el nuevo plugin al iniciar. Verificar en la pestaña "Conexión" que el generador aparece en la lista desplegable.

---

## Crear un Plugin de Osciloscopio

### Paso 1: Crear la carpeta del plugin

```bash
mkdir -p app/plugins/oscilloscopes/mi_osciloscopio/
touch app/plugins/oscilloscopes/mi_osciloscopio/__init__.py
```

### Paso 2: Implementar la clase del driver

Crear el archivo `app/plugins/oscilloscopes/mi_osciloscopio/__init__.py`:

```python
"""
Plugin: Mi Osciloscopio
Protocolo: SCPI sobre <LAN/USB>
"""

import numpy as np
from app.core import BaseOscilloscope


class MiOsciloscopioDriver(BaseOscilloscope):
    """Driver para Mi Osciloscopio."""

    NAME = "Mi Osciloscopio"
    DESCRIPTION = "Driver para el osciloscopio Mi Osciloscopio"
    CONNECTION_TYPE = "lan"  # 'serial', 'usb', 'lan'
    CHANNELS = 4

    def __init__(self):
        self._connected = False
        self._inst = None
        self._rm = None

    # === Conexión ===

    def connect(self, ip: str = '192.168.1.100', **kwargs) -> bool:
        """Conectar al osciloscopio por LAN."""
        try:
            import pyvisa
            self._rm = pyvisa.ResourceManager('@py')
            visa_str = f'TCPIP0::{ip}::inst0::INSTR'
            self._inst = self._rm.open_resource(visa_str)
            self._inst.timeout = 5000
            self._connected = True
            return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            self._connected = False
            return False

    def disconnect(self) -> None:
        """Desconectar del osciloscopio."""
        if self._inst:
            self._inst.close()
        if self._rm:
            self._rm.close()
        self._connected = False

    def is_connected(self) -> bool:
        """Verificar conexión."""
        return self._connected

    # === Identificación ===

    def get_id(self) -> str:
        """Obtener ID del instrumento."""
        return self._inst.query('*IDN?').strip()

    # === Canal ===

    def setup_channel(self, channel: int, scale: float,
                      coupling: str = 'DC', probe: float = 1.0) -> None:
        """Configurar un canal."""
        self._inst.write(f':CHAN{channel}:DISP ON')
        self._inst.write(f':CHAN{channel}:COUP {coupling}')
        self._inst.write(f':CHAN{channel}:SCAL {scale}')
        self._inst.write(f':CHAN{channel}:PROB {probe}')

    # === Mediciones ===

    def measure_vpp(self, channel: int) -> float:
        """Medir Vpp."""
        result = self._inst.query(f':MEAS:ITEM? VPP,CHAN{channel}')
        return float(result)

    def measure_frequency(self, channel: int) -> float:
        """Medir frecuencia."""
        result = self._inst.query(f':MEAS:ITEM? FREQ,CHAN{channel}')
        return float(result)

    def measure_vrms(self, channel: int) -> float:
        """Medir Vrms."""
        result = self._inst.query(f':MEAS:ITEM? VRMS,CHAN{channel}')
        return float(result)

    # === Control de Adquisición ===

    def run(self) -> None:
        """Iniciar adquisición."""
        self._inst.write(':RUN')

    def stop(self) -> None:
        """Detener adquisición."""
        self._inst.write(':STOP')

    # === Timebase ===

    def set_timebase(self, scale_s: float) -> None:
        """Configurar base de tiempo."""
        self._inst.write(f':TIM:MAIN:SCAL {scale_s}')


# === Registro del Plugin ===

def register():
    """Registrar el plugin en el sistema."""
    return {
        'name': 'Mi Osciloscopio',
        'type': 'oscilloscope',
        'class': MiOsciloscopioDriver,
        'description': 'Driver para Mi Osciloscopio (SCPI/LAN)',
        'connection_type': 'lan',
        'icon': None,
    }
```

---

## Registro del Plugin

### Función `register()`

Cada plugin **debe** exportar una función `register()` en su `__init__.py`. Esta función devuelve un diccionario con la información del plugin.

### Formato del Diccionario de Registro

```python
def register():
    """Registrar el plugin en el sistema."""
    return {
        'name': str,              # Nombre visible en la interfaz
        'type': str,              # 'generator' o 'oscilloscope'
        'class': type,            # Clase del driver (hereda de Base*)
        'description': str,       # Descripción breve
        'connection_type': str,   # 'serial', 'usb', 'lan'
        'icon': str | None,       # Ruta al icono (opcional)
    }
```

### Campos Requeridos

| Campo | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `name` | `str` | Nombre visible del instrumento | `'Rigol DHO804'` |
| `type` | `str` | Tipo de instrumento | `'generator'` o `'oscilloscope'` |
| `class` | `type` | Referencia a la clase del driver | `RigolDHO804Driver` |
| `description` | `str` | Descripción breve | `'Osciloscopio 70MHz 4CH'` |
| `connection_type` | `str` | Tipo de conexión | `'serial'`, `'usb'`, `'lan'` |

### Campos Opcionales

| Campo | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `icon` | `str \| None` | Ruta al archivo de icono | `'assets/icons/rigol.png'` |

---

## Ejemplo Completo: Plugin Simulador

Este ejemplo muestra un plugin completo que simula un generador y un osciloscopio **sin hardware real**, útil para desarrollo y testing.

### Generador Simulado

```bash
mkdir -p app/plugins/generators/simulator/
```

`app/plugins/generators/simulator/__init__.py`:

```python
"""
Plugin: Generador Simulado
Simula un generador de funciones para desarrollo y testing.
No requiere hardware real.
"""

import time
import numpy as np
from app.core import BaseGenerator


class SimulatorGenerator(BaseGenerator):
    """Generador de funciones simulado para testing."""

    NAME = "Simulador"
    DESCRIPTION = "Generador simulado (sin hardware)"
    CONNECTION_TYPE = "none"

    def __init__(self):
        self._connected = False
        self._channels = {
            1: {
                'frequency': 1000.0,
                'amplitude': 1.0,
                'waveform': 'sine',
                'offset': 0.0,
                'output': False,
                'duty': 50.0,
            },
            2: {
                'frequency': 1000.0,
                'amplitude': 1.0,
                'waveform': 'sine',
                'offset': 0.0,
                'output': False,
                'duty': 50.0,
            }
        }
        self._phase = 0.0

    def connect(self, **kwargs) -> bool:
        """Simular conexión (siempre exitosa)."""
        time.sleep(0.1)  # Simular delay de conexión
        self._connected = True
        return True

    def disconnect(self) -> None:
        """Simular desconexión."""
        self._connected = False

    def is_connected(self) -> bool:
        return self._connected

    def get_id(self) -> str:
        return "SIMULATOR,GenFunc,SIM001,1.0.0"

    def set_frequency(self, channel: int, frequency_hz: float) -> None:
        self._validate_channel(channel)
        if not (0.01 <= frequency_hz <= 25e6):
            raise ValueError(f"Frecuencia fuera de rango: {frequency_hz}")
        self._channels[channel]['frequency'] = frequency_hz

    def set_amplitude(self, channel: int, amplitude_vpp: float) -> None:
        self._validate_channel(channel)
        if not (0 <= amplitude_vpp <= 20):
            raise ValueError(f"Amplitud fuera de rango: {amplitude_vpp}")
        self._channels[channel]['amplitude'] = amplitude_vpp

    def set_waveform(self, channel: int, waveform: str) -> None:
        self._validate_channel(channel)
        valid = ['sine', 'square', 'triangle', 'pulse']
        if waveform.lower() not in valid:
            raise ValueError(f"Forma de onda inválida: {waveform}")
        self._channels[channel]['waveform'] = waveform.lower()

    def set_offset(self, channel: int, offset_v: float) -> None:
        self._validate_channel(channel)
        self._channels[channel]['offset'] = offset_v

    def set_output(self, channel: int, enabled: bool) -> None:
        self._validate_channel(channel)
        self._channels[channel]['output'] = enabled

    def set_duty_cycle(self, channel: int, duty_percent: float) -> None:
        self._validate_channel(channel)
        if not (0 <= duty_percent <= 100):
            raise ValueError(f"Ciclo de trabajo fuera de rango: {duty_percent}")
        self._channels[channel]['duty'] = duty_percent

    def set_phase(self, phase_deg: float) -> None:
        if not (0 <= phase_deg < 360):
            raise ValueError(f"Fase fuera de rango: {phase_deg}")
        self._phase = phase_deg

    # --- Métodos de simulación ---

    def get_channel_state(self, channel: int) -> dict:
        """Obtener estado actual de un canal (para testing)."""
        self._validate_channel(channel)
        return self._channels[channel].copy()

    def generate_signal(self, channel: int, t: np.ndarray) -> np.ndarray:
        """Generar la señal simulada para un array de tiempo dado."""
        ch = self._channels[channel]
        freq = ch['frequency']
        amp = ch['amplitude'] / 2  # Convertir Vpp a amplitud
        offset = ch['offset']
        waveform = ch['waveform']

        phase = 0.0
        if channel == 2:
            phase = np.deg2rad(self._phase)

        if waveform == 'sine':
            signal = amp * np.sin(2 * np.pi * freq * t + phase) + offset
        elif waveform == 'square':
            signal = amp * np.sign(np.sin(2 * np.pi * freq * t + phase)) + offset
        elif waveform == 'triangle':
            signal = amp * (2 / np.pi) * np.arcsin(
                np.sin(2 * np.pi * freq * t + phase)
            ) + offset
        elif waveform == 'pulse':
            duty = ch['duty'] / 100.0
            period = 1.0 / freq
            phase_t = (t + phase / (2 * np.pi * freq)) % period
            signal = np.where(phase_t < duty * period, amp, -amp) + offset
        else:
            signal = np.zeros_like(t) + offset

        return signal

    def _validate_channel(self, channel: int):
        if channel not in (1, 2):
            raise ValueError(f"Canal inválido: {channel}. Debe ser 1 o 2.")


def register():
    """Registrar el plugin simulador de generador."""
    return {
        'name': 'Simulador',
        'type': 'generator',
        'class': SimulatorGenerator,
        'description': 'Generador simulado para desarrollo y testing (sin hardware)',
        'connection_type': 'none',
        'icon': None,
    }
```

### Osciloscopio Simulado

```bash
mkdir -p app/plugins/oscilloscopes/simulator/
```

`app/plugins/oscilloscopes/simulator/__init__.py`:

```python
"""
Plugin: Osciloscopio Simulado
Simula un osciloscopio para desarrollo y testing.
Genera mediciones simuladas basadas en la señal del generador simulado.
"""

import time
import numpy as np
from app.core import BaseOscilloscope


class SimulatorOscilloscope(BaseOscilloscope):
    """Osciloscopio simulado para testing."""

    NAME = "Simulador"
    DESCRIPTION = "Osciloscopio simulado (sin hardware)"
    CONNECTION_TYPE = "none"
    CHANNELS = 2

    def __init__(self):
        self._connected = False
        self._running = False
        self._timebase = 0.001  # 1 ms/div
        self._channels = {
            1: {'scale': 1.0, 'coupling': 'DC', 'probe': 1.0, 'enabled': True},
            2: {'scale': 1.0, 'coupling': 'DC', 'probe': 1.0, 'enabled': False},
        }
        # Parámetros de señal simulada (configurados externamente)
        self._sim_frequency = 1000.0
        self._sim_amplitude = 2.0
        self._sim_noise = 0.02  # 2% de ruido

    def connect(self, **kwargs) -> bool:
        time.sleep(0.1)
        self._connected = True
        return True

    def disconnect(self) -> None:
        self._connected = False
        self._running = False

    def is_connected(self) -> bool:
        return self._connected

    def get_id(self) -> str:
        return "SIMULATOR,Oscilloscope,SIM001,1.0.0"

    def setup_channel(self, channel: int, scale: float,
                      coupling: str = 'DC', probe: float = 1.0) -> None:
        self._channels[channel] = {
            'scale': scale,
            'coupling': coupling,
            'probe': probe,
            'enabled': True,
        }

    def measure_vpp(self, channel: int) -> float:
        """Simular medición de Vpp con ruido aleatorio."""
        noise = np.random.normal(0, self._sim_noise * self._sim_amplitude)
        return self._sim_amplitude + noise

    def measure_frequency(self, channel: int) -> float:
        """Simular medición de frecuencia."""
        noise = np.random.normal(0, self._sim_frequency * 0.001)
        return self._sim_frequency + noise

    def measure_vrms(self, channel: int) -> float:
        """Simular medición de Vrms (para senoidal: Vpp / (2√2))."""
        vpp = self.measure_vpp(channel)
        return vpp / (2 * np.sqrt(2))

    def measure_phase(self, ch_source: int, ch_reference: int) -> float:
        """Simular medición de fase."""
        return np.random.normal(0, 2.0)  # 0° ± 2°

    def run(self) -> None:
        self._running = True

    def stop(self) -> None:
        self._running = False

    def set_timebase(self, scale_s: float) -> None:
        self._timebase = scale_s

    def capture_waveform(self, channel: int):
        """Generar una forma de onda simulada."""
        points = 1000
        duration = self._timebase * 10  # 10 divisiones
        t = np.linspace(0, duration, points)
        amp = self._sim_amplitude / 2
        signal = amp * np.sin(2 * np.pi * self._sim_frequency * t)
        noise = np.random.normal(0, self._sim_noise * amp, points)
        return t, signal + noise

    # --- Métodos de configuración del simulador ---

    def set_sim_signal(self, frequency: float, amplitude: float):
        """Configurar la señal simulada (para testing)."""
        self._sim_frequency = frequency
        self._sim_amplitude = amplitude


def register():
    """Registrar el plugin simulador de osciloscopio."""
    return {
        'name': 'Simulador',
        'type': 'oscilloscope',
        'class': SimulatorOscilloscope,
        'description': 'Osciloscopio simulado para desarrollo y testing (sin hardware)',
        'connection_type': 'none',
        'icon': None,
    }
```

---

## Estructura de Archivos

### Plugin Mínimo

```
app/plugins/generators/mi_generador/
└── __init__.py          # Driver + función register()
```

### Plugin con Archivos Adicionales

```
app/plugins/generators/mi_generador/
├── __init__.py          # Exporta register() e importa el driver
├── driver.py            # Implementación del driver
├── protocol.py          # Funciones de protocolo de bajo nivel
├── constants.py         # Constantes y tablas de referencia
└── utils.py             # Funciones auxiliares
```

### Ejemplo de `__init__.py` con Importación

```python
"""Plugin: Mi Generador"""
from .driver import MiGeneradorDriver


def register():
    return {
        'name': 'Mi Generador',
        'type': 'generator',
        'class': MiGeneradorDriver,
        'description': 'Driver para Mi Generador',
        'connection_type': 'serial',
        'icon': None,
    }
```

### Estructura Completa del Proyecto

```
app/
├── __init__.py
├── core/
│   ├── __init__.py           # Exporta BaseGenerator, BaseOscilloscope
│   ├── base_generator.py     # Clase abstracta BaseGenerator
│   └── base_oscilloscope.py  # Clase abstracta BaseOscilloscope
├── plugins/
│   ├── __init__.py           # Sistema de detección de plugins
│   ├── generators/
│   │   ├── __init__.py
│   │   ├── fy3200s/
│   │   │   └── __init__.py   # Plugin FY3200S
│   │   ├── hantek_awg/
│   │   │   └── __init__.py   # Plugin Hantek AWG
│   │   └── simulator/        # ← Nuevo plugin
│   │       └── __init__.py
│   └── oscilloscopes/
│       ├── __init__.py
│       ├── rigol_dho804/
│       │   └── __init__.py   # Plugin Rigol DHO804
│       ├── hantek_dso2d15/
│       │   └── __init__.py   # Plugin Hantek DSO2D15
│       └── simulator/        # ← Nuevo plugin
│           └── __init__.py
├── tabs/
│   └── __init__.py
└── widgets/
    └── __init__.py
```

---

## Testing de Plugins

### Test Unitario Básico

```python
"""tests/test_mi_generador.py"""

import unittest


class TestMiGenerador(unittest.TestCase):
    """Tests para el plugin Mi Generador."""

    def setUp(self):
        """Crear instancia del driver para cada test."""
        from app.plugins.generators.mi_generador import MiGeneradorDriver
        self.gen = MiGeneradorDriver()

    def test_register(self):
        """Verificar que register() devuelve el formato correcto."""
        from app.plugins.generators.mi_generador import register
        info = register()

        self.assertIn('name', info)
        self.assertIn('type', info)
        self.assertIn('class', info)
        self.assertEqual(info['type'], 'generator')
        self.assertIsNotNone(info['class'])

    def test_initial_state(self):
        """Verificar estado inicial."""
        self.assertFalse(self.gen.is_connected())

    def test_connect_disconnect(self):
        """Verificar conexión y desconexión."""
        # Nota: Este test requiere hardware real o un mock
        # Para el simulador:
        result = self.gen.connect()
        self.assertTrue(result)
        self.assertTrue(self.gen.is_connected())

        self.gen.disconnect()
        self.assertFalse(self.gen.is_connected())

    def test_set_frequency(self):
        """Verificar configuración de frecuencia."""
        self.gen.connect()
        # No debe lanzar excepción
        self.gen.set_frequency(1, 1000.0)

    def test_set_amplitude(self):
        """Verificar configuración de amplitud."""
        self.gen.connect()
        self.gen.set_amplitude(1, 2.5)

    def test_set_waveform(self):
        """Verificar configuración de forma de onda."""
        self.gen.connect()
        self.gen.set_waveform(1, 'sine')
        self.gen.set_waveform(1, 'square')

    def test_invalid_channel(self):
        """Verificar manejo de canal inválido."""
        self.gen.connect()
        with self.assertRaises(ValueError):
            self.gen.set_frequency(3, 1000.0)


if __name__ == '__main__':
    unittest.main()
```

### Ejecutar Tests

```bash
# Desde el directorio raíz del proyecto
source venv/bin/activate

# Ejecutar todos los tests
python3 -m pytest tests/ -v

# Ejecutar solo tests de un plugin
python3 -m pytest tests/test_mi_generador.py -v

# Ejecutar con cobertura
python3 -m pytest tests/ --cov=app.plugins -v
```

### Test con el Plugin Simulador

```python
"""Ejemplo de test usando el plugin simulador."""

import numpy as np
from app.plugins.generators.simulator import SimulatorGenerator
from app.plugins.oscilloscopes.simulator import SimulatorOscilloscope


def test_bode_simulado():
    """Simular un barrido de Bode completo sin hardware."""

    gen = SimulatorGenerator()
    osc = SimulatorOscilloscope()

    # Conectar
    gen.connect()
    osc.connect()

    # Configurar
    gen.set_waveform(1, 'sine')
    gen.set_amplitude(1, 2.0)
    gen.set_output(1, True)

    # Barrido
    frecuencias = np.logspace(2, 5, 20)  # 100 Hz a 100 kHz

    for freq in frecuencias:
        gen.set_frequency(1, freq)
        osc.set_sim_signal(freq, 2.0)  # Configurar señal simulada

        vpp = osc.measure_vpp(1)
        measured_freq = osc.measure_frequency(1)

        print(f"f={freq:10.1f} Hz | Vpp={vpp:.3f} V | f_med={measured_freq:.1f} Hz")

    # Desconectar
    gen.disconnect()
    osc.disconnect()

    print("\n✅ Barrido simulado completado exitosamente")


if __name__ == '__main__':
    test_bode_simulado()
```

---

## Buenas Prácticas

### Diseño del Driver

| Práctica | Descripción |
|---|---|
| **Herencia** | Siempre heredar de `BaseGenerator` o `BaseOscilloscope` |
| **`register()`** | Siempre implementar la función `register()` en `__init__.py` |
| **Excepciones** | Usar excepciones descriptivas para errores de conexión y parámetros |
| **Validación** | Validar rangos de parámetros antes de enviar comandos |
| **Estado** | Mantener un estado interno consistente (`_connected`, etc.) |
| **Documentación** | Documentar el protocolo del instrumento en `docs/` |

### Comunicación con el Instrumento

| Práctica | Descripción |
|---|---|
| **Timeout** | Siempre configurar timeouts para lecturas |
| **Delays** | Respetar los tiempos de espera del instrumento entre comandos |
| **Reintentos** | Implementar lógica de reintentos para comandos críticos |
| **Limpieza** | Limpiar buffers antes de comandos importantes |
| **Desconexión limpia** | Desactivar salidas antes de desconectar |

### Testing

| Práctica | Descripción |
|---|---|
| **Simulador** | Crear un modo simulador para testing sin hardware |
| **Mocks** | Usar mocks para simular la comunicación serial/USB/LAN |
| **Tests unitarios** | Probar cada método del driver de forma aislada |
| **Tests de integración** | Probar el flujo completo con el simulador |

### Convenciones de Código

| Convención | Ejemplo |
|---|---|
| **Nombre de clase** | `CamelCase` — `RigolDHO804Driver` |
| **Nombre de plugin** | `snake_case` — `rigol_dho804` |
| **Atributos privados** | Prefijo `_` — `self._connected` |
| **Docstrings** | Google style — `Args:`, `Returns:`, `Raises:` |
| **Type hints** | Siempre que sea posible — `def connect(self, ip: str) -> bool:` |

---

## Referencia de la API

### BaseGenerator — Métodos Requeridos

| Método | Firma | Descripción |
|---|---|---|
| `connect` | `(**kwargs) -> bool` | Conectar al instrumento |
| `disconnect` | `() -> None` | Desconectar |
| `is_connected` | `() -> bool` | Estado de conexión |
| `get_id` | `() -> str` | Identificación |
| `set_frequency` | `(channel: int, frequency_hz: float) -> None` | Frecuencia |
| `set_amplitude` | `(channel: int, amplitude_vpp: float) -> None` | Amplitud |
| `set_waveform` | `(channel: int, waveform: str) -> None` | Forma de onda |
| `set_offset` | `(channel: int, offset_v: float) -> None` | Offset DC |
| `set_output` | `(channel: int, enabled: bool) -> None` | Salida ON/OFF |

### BaseGenerator — Métodos Opcionales

| Método | Firma | Descripción |
|---|---|---|
| `set_duty_cycle` | `(channel: int, duty_percent: float) -> None` | Ciclo de trabajo |
| `set_phase` | `(phase_deg: float) -> None` | Fase entre canales |

### BaseOscilloscope — Métodos Requeridos

| Método | Firma | Descripción |
|---|---|---|
| `connect` | `(**kwargs) -> bool` | Conectar al instrumento |
| `disconnect` | `() -> None` | Desconectar |
| `is_connected` | `() -> bool` | Estado de conexión |
| `get_id` | `() -> str` | Identificación |
| `setup_channel` | `(channel, scale, coupling, probe) -> None` | Configurar canal |
| `measure_vpp` | `(channel: int) -> float` | Medir Vpp |
| `measure_frequency` | `(channel: int) -> float` | Medir frecuencia |
| `measure_vrms` | `(channel: int) -> float` | Medir Vrms |
| `run` | `() -> None` | Iniciar adquisición |
| `stop` | `() -> None` | Detener adquisición |
| `set_timebase` | `(scale_s: float) -> None` | Base de tiempo |

### BaseOscilloscope — Métodos Opcionales

| Método | Firma | Descripción |
|---|---|---|
| `measure_phase` | `(ch_source, ch_reference) -> float` | Fase relativa |
| `capture_waveform` | `(channel: int) -> Tuple[ndarray, ndarray]` | Captura de onda |

### Diccionario de Registro

| Campo | Tipo | Requerido | Descripción |
|---|---|---|---|
| `name` | `str` | ✅ | Nombre del instrumento |
| `type` | `str` | ✅ | `'generator'` o `'oscilloscope'` |
| `class` | `type` | ✅ | Clase del driver |
| `description` | `str` | ✅ | Descripción breve |
| `connection_type` | `str` | ✅ | `'serial'`, `'usb'`, `'lan'`, `'none'` |
| `icon` | `str \| None` | ❌ | Ruta al icono |

---

*Guía de desarrollo de plugins — Bode Plot v1.0*
