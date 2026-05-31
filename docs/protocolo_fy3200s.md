# Protocolo Serial — FeelTech FY3200S

> **Documentación completa del protocolo de comunicación serial del generador de funciones FeelTech FY3200S.**

---

## 📋 Tabla de Contenidos

- [Información General](#información-general)
- [Parámetros de Conexión](#parámetros-de-conexión)
- [Estructura de Comandos](#estructura-de-comandos)
- [Tabla de Comandos — Configuración](#tabla-de-comandos--configuración)
- [Tabla de Comandos — Consulta](#tabla-de-comandos--consulta)
- [Tabla de Comandos — Barrido (Sweep)](#tabla-de-comandos--barrido-sweep)
- [Formato de Frecuencia](#formato-de-frecuencia)
- [Formas de Onda](#formas-de-onda)
- [Códigos de Respuesta](#códigos-de-respuesta)
- [Formas de Onda Arbitrarias (ARB)](#formas-de-onda-arbitrarias-arb)
- [Ejemplos en Python](#ejemplos-en-python)
- [Limitaciones Conocidas](#limitaciones-conocidas)
- [Referencias](#referencias)

---

## Información General

| Parámetro | Valor |
|---|---|
| **Fabricante** | FeelTech (Shenzhen) |
| **Modelo** | FY3200S |
| **Tipo** | Generador de funciones DDS de doble canal |
| **Frecuencia máxima** | 24 MHz (senoidal), 6 MHz (cuadrada/triangular) |
| **Resolución de frecuencia** | 0.01 Hz |
| **Amplitud** | 0 – 20 Vpp |
| **Canales** | 2 (CH1 y CH2) |
| **Resolución DDS** | 14 bits |
| **Interfaz USB** | Chip CH340 (USB-Serial) |
| **Driver Linux** | `ch341` (incluido en el kernel) |

---

## Parámetros de Conexión

| Parámetro | Valor |
|---|---|
| **Velocidad (Baud rate)** | 9600 |
| **Bits de datos** | 8 |
| **Paridad** | Ninguna (N) |
| **Bits de parada** | 1 |
| **Control de flujo** | Ninguno |
| **Terminador de línea** | `\n` (LF, 0x0A) |
| **Puerto típico en Linux** | `/dev/ttyUSB0` |
| **USB VID:PID** | `1a86:7523` |

**Resumen:** `9600 8N1`, terminador `\n`

---

## Estructura de Comandos

### Formato general

```
<prefijo_canal><comando><valor>\n
```

- **Prefijo de canal:** Define a qué canal se dirige el comando
- **Comando:** Letra que identifica la operación
- **Valor:** Parámetro numérico o de configuración
- **Terminador:** Siempre `\n` (0x0A)

### Prefijos de Canal

| Prefijo | Canal | Descripción |
|---|---|---|
| `b` | CH1 | Comandos dirigidos al Canal 1 |
| `d` | CH2 | Comandos dirigidos al Canal 2 |
| `c` | — | Comandos de consulta (query) |

> **⚠️ Importante:** Los comandos se envían como **texto ASCII**. No hay protocolo binario.

---

## Tabla de Comandos — Configuración

### Forma de Onda

| Comando | Canal | Formato | Descripción | Ejemplo |
|---|---|---|---|---|
| `bw` | CH1 | `bw<N>\n` | Configurar forma de onda CH1 | `bw0\n` → Senoidal |
| `dw` | CH2 | `dw<N>\n` | Configurar forma de onda CH2 | `dw1\n` → Triangular |

Valores de `<N>` — ver sección [Formas de Onda](#formas-de-onda).

### Frecuencia

| Comando | Canal | Formato | Descripción | Ejemplo |
|---|---|---|---|---|
| `bf` | CH1 | `bf<FFFFFFFFF>\n` | Configurar frecuencia CH1 (9 dígitos) | `bf000100000\n` → 1 kHz |
| `df` | CH2 | `df<FFFFFFFFF>\n` | Configurar frecuencia CH2 (9 dígitos) | `df001000000\n` → 10 kHz |

> **Nota:** El valor de frecuencia se expresa en **centésimas de Hz** con 9 dígitos, rellenado con ceros a la izquierda. Ver sección [Formato de Frecuencia](#formato-de-frecuencia).

### Amplitud

| Comando | Canal | Formato | Descripción | Ejemplo |
|---|---|---|---|---|
| `ba` | CH1 | `ba<VVVV>\n` | Configurar amplitud CH1 (mV) | `ba1000\n` → 1.000 V |
| `da` | CH2 | `da<VVVV>\n` | Configurar amplitud CH2 (mV) | `da5000\n` → 5.000 V |

> **Nota:** El valor de amplitud se expresa en **milivoltios** (mV). `ba1000` = 1.000 Vpp. Algunos firmwares interpretan el valor de forma diferente — ver [Limitaciones Conocidas](#limitaciones-conocidas).

### Offset DC

| Comando | Canal | Formato | Descripción | Ejemplo |
|---|---|---|---|---|
| `bo` | CH1 | `bo<OFFSET>\n` | Configurar offset DC CH1 | `bo100\n` → +1.00 V |
| `do` | CH2 | `do<OFFSET>\n` | Configurar offset DC CH2 | `do000\n` → 0 V |

> **Nota:** El formato exacto del offset puede variar entre versiones de firmware. Generalmente, el valor representa centésimas de voltio con signo implícito.

### Ciclo de Trabajo (Duty Cycle)

| Comando | Canal | Formato | Descripción | Ejemplo |
|---|---|---|---|---|
| `bd` | CH1 | `bd<DD.D>\n` | Configurar ciclo de trabajo CH1 | `bd50.0\n` → 50.0% |
| `dd` | CH2 | `dd<DD.D>\n` | Configurar ciclo de trabajo CH2 | `dd25.0\n` → 25.0% |

> **Nota:** Aplica solo a ondas cuadradas y de pulso. El formato puede incluir un decimal.

### Salida ON/OFF

| Comando | Canal | Formato | Descripción | Ejemplo |
|---|---|---|---|---|
| `bg` | CH1 | `bg<N>\n` | Activar/desactivar salida CH1 | `bg1\n` → ON, `bg0\n` → OFF |
| `dg` | CH2 | `dg<N>\n` | Activar/desactivar salida CH2 | `dg1\n` → ON, `dg0\n` → OFF |

| Valor | Estado |
|---|---|
| `0` | Salida desactivada (OFF) |
| `1` | Salida activada (ON) |

### Fase (Solo CH2)

| Comando | Canal | Formato | Descripción | Ejemplo |
|---|---|---|---|---|
| `dp` | CH2 | `dp<PPP.P>\n` | Configurar fase CH2 relativa a CH1 | `dp090.0\n` → 90° |

| Parámetro | Rango |
|---|---|
| Fase | 0.0° — 359.9° |

---

## Tabla de Comandos — Consulta

Los comandos de consulta usan el prefijo `c` y devuelven el estado actual del instrumento.

| Comando | Formato | Descripción | Respuesta típica |
|---|---|---|---|
| `cf` | `cf\n` | Consultar frecuencia CH1 | `cf000100000\n` (1 kHz) |
| `cd` | `cd\n` | Consultar frecuencia CH2 | `cd001000000\n` (10 kHz) |
| `ce` | `ce\n` | Consultar información del modelo | String de identificación |
| `cc` | `cc\n` | Consultar estado general | Estado del instrumento |

> **Nota:** Las respuestas de consulta pueden variar significativamente entre versiones de firmware. Algunas versiones devuelven datos binarios parciales mezclados con ASCII.

---

## Tabla de Comandos — Barrido (Sweep)

Los comandos de barrido permiten configurar un barrido de frecuencia automático en el generador.

| Comando | Formato | Descripción | Ejemplo |
|---|---|---|---|
| `bb` | `bb<FFFFFFFFF>\n` | Frecuencia inicial del barrido (centésimas Hz) | `bb000010000\n` → 100 Hz |
| `be` | `be<FFFFFFFFF>\n` | Frecuencia final del barrido (centésimas Hz) | `be010000000\n` → 100 kHz |
| `bt` | `bt<TTTT>\n` | Tiempo de barrido (segundos) | `bt0010\n` → 10 s |
| `bm` | `bm<N>\n` | Modo de barrido | `bm0\n` → Lineal |
| `br` | `br<N>\n` | Iniciar/detener barrido | `br1\n` → Iniciar |

### Modos de Barrido

| Valor | Modo |
|---|---|
| `0` | Lineal |
| `1` | Logarítmico |

### Control de Barrido

| Valor | Acción |
|---|---|
| `0` | Detener barrido |
| `1` | Iniciar barrido |

---

## Formato de Frecuencia

La frecuencia se codifica como un **entero de 9 dígitos** que representa la frecuencia en **centésimas de Hertz** (0.01 Hz). Se rellena con ceros a la izquierda.

### Fórmula de Conversión

```
Valor_comando = Frecuencia_Hz × 100
```

```
Frecuencia_Hz = Valor_comando / 100
```

### Tabla de Conversión de Frecuencias

| Frecuencia Deseada | Valor (centésimas Hz) | Comando CH1 | Comando CH2 |
|---|---|---|---|
| 0.01 Hz | `000000001` | `bf000000001\n` | `df000000001\n` |
| 0.1 Hz | `000000010` | `bf000000010\n` | `df000000010\n` |
| 1 Hz | `000000100` | `bf000000100\n` | `df000000100\n` |
| 10 Hz | `000001000` | `bf000001000\n` | `df000001000\n` |
| 100 Hz | `000010000` | `bf000010000\n` | `df000010000\n` |
| 440 Hz | `000044000` | `bf000044000\n` | `df000044000\n` |
| 1 kHz | `000100000` | `bf000100000\n` | `df000100000\n` |
| 10 kHz | `001000000` | `bf001000000\n` | `df001000000\n` |
| 100 kHz | `010000000` | `bf010000000\n` | `df010000000\n` |
| 1 MHz | `100000000` | `bf100000000\n` | `df100000000\n` |
| 10 MHz | `999999999` | — | — |
| 24 MHz | — | — | — |

> **⚠️ Nota:** Para frecuencias superiores a ~10 MHz, el formato de 9 dígitos puede no ser suficiente. El FY3200S tiene un límite práctico dependiente de la forma de onda.

### Función de conversión (Python)

```python
def freq_to_command(freq_hz: float) -> str:
    """Convierte frecuencia en Hz al formato de 9 dígitos del FY3200S."""
    value = int(freq_hz * 100)
    return f"{value:09d}"

# Ejemplos:
print(freq_to_command(1000))    # '000100000'  → 1 kHz
print(freq_to_command(440))     # '000044000'  → 440 Hz
print(freq_to_command(0.5))     # '000000050'  → 0.5 Hz
```

---

## Formas de Onda

### Formas de Onda Estándar

| Valor | Forma de Onda | Nombre en inglés |
|---|---|---|
| `0` | Senoidal | Sine |
| `1` | Triangular | Triangle |
| `2` | Cuadrada | Square |
| `3` | Pulso | Pulse |

### Formas de Onda Adicionales (según firmware)

Algunos firmwares del FY3200S soportan formas de onda adicionales:

| Valor | Forma de Onda | Notas |
|---|---|---|
| `4` | Diente de sierra ascendente | Sawtooth Up |
| `5` | Diente de sierra descendente | Sawtooth Down |
| `6` – `15` | Formas de onda predefinidas | Varía según firmware |
| `100` – `103` | Arbitrarias (DDS_WAVE0 – DDS_WAVE3) | Definidas por el usuario |

> **⚠️ Nota:** Los valores de formas de onda adicionales (>3) pueden variar entre versiones de firmware. Se recomienda probar con el firmware específico de tu unidad.

---

## Códigos de Respuesta

El FY3200S responde a los comandos con códigos de un solo carácter.

| Respuesta | Significado | Descripción |
|---|---|---|
| `W` | **Success** (Éxito) | El comando fue recibido y ejecutado correctamente |
| `C` | **Ready/Error** | Estado listo o error — el contexto determina el significado |

### Comportamiento de respuestas

```
TX: bf000100000\n    →  Configurar 1 kHz en CH1
RX: W\n              →  Éxito

TX: bw0\n            →  Configurar senoidal en CH1
RX: W\n              →  Éxito

TX: cf\n             →  Consultar frecuencia
RX: C000100000\n     →  Frecuencia actual: 1 kHz
```

> **⚠️ Importante:**
> - No todas las versiones de firmware responden a todos los comandos
> - El tiempo de respuesta típico es de **50–200 ms**
> - Se recomienda implementar un **timeout de 500 ms** entre comandos
> - Algunos comandos pueden no generar respuesta en firmwares antiguos

---

## Formas de Onda Arbitrarias (ARB)

El FY3200S soporta la carga de formas de onda arbitrarias en 4 ranuras de memoria.

### Especificaciones

| Parámetro | Valor |
|---|---|
| **Ranuras disponibles** | 4 (DDS_WAVE0 — DDS_WAVE3) |
| **Puntos por forma de onda** | 2048 |
| **Resolución por punto** | 12 bits (0 – 4095) |
| **Correspondencia de valores** | `0` = -Vpp/2, `2048` = 0 V, `4095` = +Vpp/2 |

### Proceso de Carga (referencia general)

El protocolo para cargar formas de onda arbitrarias implica:

1. Seleccionar la ranura de destino (DDS_WAVE0 a DDS_WAVE3)
2. Enviar los 2048 puntos de datos en formato de 12 bits
3. Verificar la recepción

> **⚠️ Nota importante:** El protocolo exacto de carga de formas de onda arbitrarias **no está completamente documentado** por el fabricante. La información disponible proviene de ingeniería inversa de la comunidad y puede variar entre firmwares.

### Selección de forma de onda arbitraria

Una vez cargada, se selecciona con:

```
bw100\n    → DDS_WAVE0 en CH1
bw101\n    → DDS_WAVE1 en CH1
bw102\n    → DDS_WAVE2 en CH1
bw103\n    → DDS_WAVE3 en CH1
```

---

## Ejemplos en Python

### Instalación de dependencias

```bash
pip install pyserial
```

### Conexión básica

```python
import serial
import time

class FY3200S:
    """Driver básico para el generador FeelTech FY3200S."""

    def __init__(self, port: str = '/dev/ttyUSB0'):
        self.ser = serial.Serial(
            port=port,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1.0
        )
        time.sleep(0.5)  # Esperar a que el dispositivo esté listo

    def send_command(self, cmd: str) -> str:
        """Enviar un comando y leer la respuesta."""
        self.ser.write(f"{cmd}\n".encode('ascii'))
        time.sleep(0.1)  # Esperar respuesta
        response = self.ser.readline().decode('ascii', errors='ignore').strip()
        return response

    def close(self):
        """Cerrar la conexión serial."""
        self.ser.close()
```

### Configurar frecuencia

```python
def set_frequency(self, channel: int, freq_hz: float):
    """
    Configurar la frecuencia de un canal.

    Args:
        channel: 1 o 2
        freq_hz: Frecuencia en Hz (0.01 — 24000000)
    """
    prefix = 'b' if channel == 1 else 'd'
    value = int(freq_hz * 100)
    cmd = f"{prefix}f{value:09d}"
    response = self.send_command(cmd)

    if response != 'W':
        raise RuntimeError(f"Error configurando frecuencia: {response}")

# Uso:
gen = FY3200S('/dev/ttyUSB0')
gen.set_frequency(1, 1000)     # CH1 = 1 kHz
gen.set_frequency(2, 5000)     # CH2 = 5 kHz
```

### Configurar forma de onda

```python
def set_waveform(self, channel: int, waveform: int):
    """
    Configurar la forma de onda de un canal.

    Args:
        channel: 1 o 2
        waveform: 0=Sine, 1=Triangle, 2=Square, 3=Pulse
    """
    prefix = 'b' if channel == 1 else 'd'
    cmd = f"{prefix}w{waveform}"
    response = self.send_command(cmd)

    if response != 'W':
        raise RuntimeError(f"Error configurando forma de onda: {response}")

# Uso:
gen.set_waveform(1, 0)   # CH1 = Senoidal
gen.set_waveform(2, 2)   # CH2 = Cuadrada
```

### Configurar amplitud

```python
def set_amplitude(self, channel: int, amplitude_v: float):
    """
    Configurar la amplitud de un canal.

    Args:
        channel: 1 o 2
        amplitude_v: Amplitud en Vpp (0 — 20)
    """
    prefix = 'b' if channel == 1 else 'd'
    value = int(amplitude_v * 1000)  # Convertir a mV
    cmd = f"{prefix}a{value}"
    response = self.send_command(cmd)

    if response != 'W':
        raise RuntimeError(f"Error configurando amplitud: {response}")

# Uso:
gen.set_amplitude(1, 2.0)    # CH1 = 2.0 Vpp
gen.set_amplitude(2, 1.5)    # CH2 = 1.5 Vpp
```

### Control de salida

```python
def set_output(self, channel: int, enabled: bool):
    """Activar o desactivar la salida de un canal."""
    prefix = 'b' if channel == 1 else 'd'
    value = '1' if enabled else '0'
    cmd = f"{prefix}g{value}"
    response = self.send_command(cmd)

    if response != 'W':
        raise RuntimeError(f"Error controlando salida: {response}")

# Uso:
gen.set_output(1, True)    # Activar CH1
gen.set_output(2, False)   # Desactivar CH2
```

### Configurar fase

```python
def set_phase(self, phase_deg: float):
    """
    Configurar la fase de CH2 relativa a CH1.

    Args:
        phase_deg: Fase en grados (0.0 — 359.9)
    """
    cmd = f"dp{phase_deg:05.1f}"
    response = self.send_command(cmd)

    if response != 'W':
        raise RuntimeError(f"Error configurando fase: {response}")

# Uso:
gen.set_phase(90.0)    # CH2 desfasado 90° respecto a CH1
gen.set_phase(180.0)   # CH2 en contrafase
```

### Ejemplo completo: Barrido de frecuencia

```python
import serial
import time

def barrido_frecuencia():
    """Ejemplo de barrido de frecuencia manual con el FY3200S."""

    gen = FY3200S('/dev/ttyUSB0')

    # Configurar CH1: Senoidal, 2 Vpp
    gen.set_waveform(1, 0)       # Senoidal
    gen.set_amplitude(1, 2.0)    # 2 Vpp
    gen.set_output(1, True)      # Activar salida

    # Barrido de 100 Hz a 100 kHz (10 puntos logarítmicos)
    import numpy as np
    frecuencias = np.logspace(2, 5, 10)  # 100 Hz a 100 kHz

    for freq in frecuencias:
        gen.set_frequency(1, freq)
        print(f"Frecuencia: {freq:.1f} Hz")
        time.sleep(0.5)  # Esperar estabilización

    # Desactivar salida al terminar
    gen.set_output(1, False)
    gen.close()

if __name__ == '__main__':
    barrido_frecuencia()
```

---

## Limitaciones Conocidas

### Variaciones de Firmware

| Aspecto | Descripción |
|---|---|
| **Versiones de firmware** | Existen múltiples versiones de firmware del FY3200S, y los comandos pueden variar ligeramente entre ellas |
| **Respuestas inconsistentes** | Algunas versiones no responden a ciertos comandos de consulta |
| **Formato de amplitud** | El formato del valor de amplitud puede variar (mV vs. centésimas de V) |
| **Formas de onda adicionales** | Los códigos de formas de onda >3 no son estándar entre versiones |

### Limitaciones del Protocolo

| Limitación | Descripción |
|---|---|
| **Velocidad** | 9600 baud es lento para configuración rápida de parámetros |
| **Sin handshake** | No hay protocolo de handshake; se depende de delays |
| **Consultas limitadas** | Los comandos de consulta no siempre devuelven información completa |
| **ARB no documentado** | El protocolo de carga de formas arbitrarias no está oficialmente documentado |
| **Un comando a la vez** | No se deben enviar múltiples comandos sin esperar respuesta |

### Consejos de Implementación

1. **Siempre esperar** al menos 100 ms entre comandos
2. **Implementar timeout** de 500 ms para lecturas
3. **Verificar respuesta** `W` después de cada comando
4. **Limpiar buffer** serial antes de enviar comandos críticos:
   ```python
   self.ser.reset_input_buffer()
   self.ser.reset_output_buffer()
   ```
5. **Probar con tu firmware** específico antes de asumir compatibilidad

---

## Referencias

### Recursos de la Comunidad

| Recurso | Enlace |
|---|---|
| **FY3200S Protocol (GitHub)** | [https://github.com/mattwach/fygen](https://github.com/mattwach/fygen) |
| **FYGen — Python Library** | Librería Python de código abierto para la familia FY de FeelTech |
| **EEVblog Forum** | [https://www.eevblog.com/forum/](https://www.eevblog.com/forum/) — Discusiones sobre el protocolo FY3200S |
| **Sigrok Wiki** | [https://sigrok.org/wiki/FeelTech_FY3200S](https://sigrok.org/wiki/FeelTech_FY3200S) — Documentación comunitaria |

### Documentación del Fabricante

> **Nota:** FeelTech no proporciona documentación oficial del protocolo serial. La información en este documento se ha recopilado de ingeniería inversa, proyectos de código abierto y experiencia práctica con el instrumento.

### Proyectos Relacionados

- **fygen** (Python) — Librería completa para generadores FeelTech FY2300/FY3200/FY6600
- **fy3200s-serial** — Scripts de ejemplo para control serial
- **Bode Plot v1.0** — Esta aplicación, que implementa el driver en `app/plugins/generators/fy3200s/`

---

*Documentación del protocolo FeelTech FY3200S — Bode Plot v1.0*
