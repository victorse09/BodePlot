# Protocolo SCPI — Rigol DHO804

> **Documentación completa del protocolo SCPI para el osciloscopio digital Rigol DHO804 (serie DHO800/DHO900).**

---

## 📋 Tabla de Contenidos

- [Información General](#información-general)
- [Conexión y Configuración](#conexión-y-configuración)
- [Introducción a SCPI](#introducción-a-scpi)
- [Comandos de Identificación](#comandos-de-identificación)
- [Comandos de Canal](#comandos-de-canal)
- [Comandos de Base de Tiempo](#comandos-de-base-de-tiempo)
- [Comandos de Trigger](#comandos-de-trigger)
- [Comandos de Adquisición](#comandos-de-adquisición)
- [Comandos de Forma de Onda](#comandos-de-forma-de-onda)
- [Comandos de Medición](#comandos-de-medición)
- [Comandos de Display](#comandos-de-display)
- [Formato de Datos de Forma de Onda](#formato-de-datos-de-forma-de-onda)
- [Conversión de Datos a Voltaje](#conversión-de-datos-a-voltaje)
- [Ejemplos en Python](#ejemplos-en-python)
- [Consejos y Buenas Prácticas](#consejos-y-buenas-prácticas)
- [Referencias](#referencias)

---

## Información General

| Parámetro | Valor |
|---|---|
| **Fabricante** | Rigol Technologies |
| **Modelo** | DHO804 |
| **Serie** | DHO800 |
| **Tipo** | Osciloscopio digital de 4 canales |
| **Ancho de banda** | 70 MHz |
| **Frecuencia de muestreo** | 1.25 GSa/s |
| **Profundidad de memoria** | 50 Mpts |
| **Resolución ADC** | 12 bits |
| **Canales analógicos** | 4 |
| **Pantalla** | 7" táctil, 1024×600 px |
| **Interfaz de red** | Ethernet 100BASE-TX (RJ45) |
| **Protocolo** | SCPI sobre TCP/IP |

---

## Conexión y Configuración

### Parámetros de Red

| Parámetro | Valor |
|---|---|
| **Protocolo** | TCP/IP |
| **Puerto SCPI** | 5025 |
| **String VISA** | `TCPIP0::<IP>::inst0::INSTR` |
| **Descubrimiento** | mDNS / Dirección IP manual |

### Configuración en el Osciloscopio

1. Presionar el botón **Utility** (Utilidades)
2. Navegar a **IO Setting** → **LAN Config**
3. Configurar:
   - **DHCP:** Activado (recomendado) o IP estática
   - **IP Address:** Ej. `192.168.1.100`
   - **Subnet Mask:** `255.255.255.0`
   - **Gateway:** `192.168.1.1`
4. Verificar que **LAN Status** muestre "Connected"

### Verificar Conectividad

```bash
# Verificar que el osciloscopio responde en la red
ping 192.168.1.100

# Verificar que el puerto SCPI está abierto
nc -zv 192.168.1.100 5025

# Prueba rápida con netcat
echo "*IDN?" | nc 192.168.1.100 5025
```

### String VISA

```
TCPIP0::192.168.1.100::inst0::INSTR
```

**Formato general:**
```
TCPIP0::<dirección_ip>::inst0::INSTR
```

---

## Introducción a SCPI

**SCPI** (Standard Commands for Programmable Instruments) es un estándar IEEE 488.2 para control de instrumentos.

### Convenciones de Notación

| Convención | Significado | Ejemplo |
|---|---|---|
| **MAYÚSCULAS** | Parte obligatoria del comando | `:CHANnel` → se puede abreviar a `:CHAN` |
| **minúsculas** | Parte opcional del comando | `:CHANnel` → `:CHAN` es suficiente |
| `<n>` | Número de canal (1–4) | `:CHAN1`, `:CHAN2` |
| `?` | Comando de consulta (query) | `:CHAN1:SCAL?` |
| `{A\|B}` | Opciones mutuamente excluyentes | `{ON\|OFF}` |

### Terminadores

| Terminador | Descripción |
|---|---|
| `\n` (LF) | Terminador de línea principal |
| `\r\n` | También aceptado |

---

## Comandos de Identificación

| Comando | Descripción | Respuesta Ejemplo |
|---|---|---|
| `*IDN?` | Identificación del instrumento | `RIGOL TECHNOLOGIES,DHO804,DHO8A241234567,00.01.02.00.03` |
| `*RST` | Reset a configuración de fábrica | — |
| `*OPC?` | Consulta de operación completada | `1` |
| `*CLS` | Limpiar registro de estado | — |

---

## Comandos de Canal

### Visualización de Canal

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:DISPlay {ON\|OFF}` | Activar/desactivar canal | `ON`, `OFF`, `1`, `0` |
| `:CHANnel<n>:DISPlay?` | Consultar estado del canal | `ON` o `OFF` |

### Acoplamiento

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:COUPling {AC\|DC\|GND}` | Configurar acoplamiento | `AC`, `DC`, `GND` |
| `:CHANnel<n>:COUPling?` | Consultar acoplamiento | `AC`, `DC`, `GND` |

### Escala Vertical

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:SCALe <valor>` | Configurar V/div | Valor en voltios, ej: `0.5` |
| `:CHANnel<n>:SCALe?` | Consultar V/div | Valor actual |

**Escalas disponibles (V/div):**

```
500µV, 1mV, 2mV, 5mV, 10mV, 20mV, 50mV, 100mV, 200mV, 500mV,
1V, 2V, 5V, 10V
```

> **Nota:** Las escalas exactas dependen del factor de atenuación de la sonda.

### Offset Vertical

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:OFFSet <valor>` | Configurar offset vertical | Valor en voltios |
| `:CHANnel<n>:OFFSet?` | Consultar offset | Valor actual |

### Límite de Ancho de Banda

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:BWLimit {ON\|OFF}` | Activar/desactivar límite BW (20 MHz) | `ON`, `OFF` |
| `:CHANnel<n>:BWLimit?` | Consultar estado BWLimit | `ON` o `OFF` |

### Factor de Sonda

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:PROBe <valor>` | Configurar factor de sonda | `0.01`, `0.1`, `1`, `10`, `100`, `1000` |
| `:CHANnel<n>:PROBe?` | Consultar factor de sonda | Valor actual |

### Tabla resumen de comandos de canal

| Comando | Forma Corta | Tipo | Ejemplo |
|---|---|---|---|
| `:CHANnel1:DISPlay ON` | `:CHAN1:DISP ON` | Escritura | Activar CH1 |
| `:CHANnel1:DISPlay?` | `:CHAN1:DISP?` | Consulta | ¿CH1 activo? |
| `:CHANnel1:COUPling DC` | `:CHAN1:COUP DC` | Escritura | Acoplamiento DC en CH1 |
| `:CHANnel2:SCALe 0.5` | `:CHAN2:SCAL 0.5` | Escritura | CH2 a 500 mV/div |
| `:CHANnel1:OFFSet 1.5` | `:CHAN1:OFFS 1.5` | Escritura | Offset de 1.5 V en CH1 |
| `:CHANnel1:BWLimit ON` | `:CHAN1:BWL ON` | Escritura | Limitar BW a 20 MHz en CH1 |
| `:CHANnel1:PROBe 10` | `:CHAN1:PROB 10` | Escritura | Sonda 10X en CH1 |

---

## Comandos de Base de Tiempo

### Escala Horizontal

| Comando | Descripción | Valores |
|---|---|---|
| `:TIMebase:MAIN:SCALe <valor>` | Configurar tiempo/div | Valor en segundos |
| `:TIMebase:MAIN:SCALe?` | Consultar tiempo/div | Valor actual |

**Escalas de tiempo disponibles:**

```
1ns, 2ns, 5ns, 10ns, 20ns, 50ns, 100ns, 200ns, 500ns,
1µs, 2µs, 5µs, 10µs, 20µs, 50µs, 100µs, 200µs, 500µs,
1ms, 2ms, 5ms, 10ms, 20ms, 50ms, 100ms, 200ms, 500ms,
1s, 2s, 5s, 10s, 20s, 50s, 100s
```

### Offset Horizontal

| Comando | Descripción | Valores |
|---|---|---|
| `:TIMebase:MAIN:OFFSet <valor>` | Configurar offset horizontal | Valor en segundos |
| `:TIMebase:MAIN:OFFSet?` | Consultar offset horizontal | Valor actual |

### Tabla resumen

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:TIMebase:MAIN:SCALe 0.001` | `:TIM:MAIN:SCAL 0.001` | 1 ms/div |
| `:TIMebase:MAIN:SCALe 0.000001` | `:TIM:MAIN:SCAL 1e-6` | 1 µs/div |
| `:TIMebase:MAIN:OFFSet 0` | `:TIM:MAIN:OFFS 0` | Sin offset horizontal |

---

## Comandos de Trigger

### Modo de Trigger

| Comando | Descripción | Valores |
|---|---|---|
| `:TRIGger:MODE {EDGE\|PULSe\|RUNT\|...}` | Tipo de trigger | `EDGE`, `PULSe`, `RUNT`, `WINDow`, `SLOP`, etc. |
| `:TRIGger:MODE?` | Consultar tipo de trigger | Valor actual |

### Sweep (Modo de Disparo)

| Comando | Descripción | Valores |
|---|---|---|
| `:TRIGger:SWEep {AUTO\|NORMal\|SINGle}` | Modo de barrido del trigger | `AUTO`, `NORMal`, `SINGle` |
| `:TRIGger:SWEep?` | Consultar modo de barrido | Valor actual |

| Modo | Descripción |
|---|---|
| `AUTO` | Adquiere continuamente, con o sin trigger |
| `NORMal` | Adquiere solo cuando se cumple la condición de trigger |
| `SINGle` | Adquiere una sola vez cuando se cumple el trigger |

### Trigger de Flanco (Edge)

| Comando | Descripción | Valores |
|---|---|---|
| `:TRIGger:EDGe:SOURce {CHAN1\|CHAN2\|CHAN3\|CHAN4\|AC}` | Fuente del trigger | `CHAN1`–`CHAN4`, `AC` |
| `:TRIGger:EDGe:SOURce?` | Consultar fuente | Valor actual |
| `:TRIGger:EDGe:SLOPe {POSitive\|NEGative\|RFALl}` | Pendiente del flanco | `POSitive`, `NEGative`, `RFALl` |
| `:TRIGger:EDGe:SLOPe?` | Consultar pendiente | Valor actual |
| `:TRIGger:EDGe:LEVel <valor>` | Nivel de trigger (V) | Valor en voltios |
| `:TRIGger:EDGe:LEVel?` | Consultar nivel | Valor actual |

### Tabla resumen

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:TRIGger:MODE EDGE` | `:TRIG:MODE EDGE` | Trigger por flanco |
| `:TRIGger:SWEep AUTO` | `:TRIG:SWE AUTO` | Modo automático |
| `:TRIGger:EDGe:SOURce CHAN1` | `:TRIG:EDGE:SOUR CHAN1` | Trigger en CH1 |
| `:TRIGger:EDGe:SLOPe POSitive` | `:TRIG:EDGE:SLOP POS` | Flanco ascendente |
| `:TRIGger:EDGe:LEVel 1.5` | `:TRIG:EDGE:LEV 1.5` | Nivel a 1.5 V |

---

## Comandos de Adquisición

### Control de Ejecución

| Comando | Descripción |
|---|---|
| `:RUN` | Iniciar adquisición continua |
| `:STOP` | Detener la adquisición |
| `:SINGle` | Adquisición de un solo disparo |
| `:TFORce` | Forzar un trigger |

### Estado de Adquisición

| Comando | Descripción | Respuesta |
|---|---|---|
| `:TRIGger:STATus?` | Estado del trigger | `TD` (triggered), `WAIT`, `RUN`, `AUTO`, `STOP` |

### Tabla resumen

| Comando | Forma Corta | Descripción |
|---|---|---|
| `:RUN` | `:RUN` | Ejecutar adquisición |
| `:STOP` | `:STOP` | Detener adquisición |
| `:SINGle` | `:SING` | Disparo único |
| `:TFORce` | `:TFOR` | Forzar trigger |

---

## Comandos de Forma de Onda

Estos comandos permiten capturar los datos de la forma de onda para procesamiento externo.

### Configuración de Lectura

| Comando | Descripción | Valores |
|---|---|---|
| `:WAVeform:SOURce <canal>` | Seleccionar canal fuente | `CHAN1`–`CHAN4`, `MATH` |
| `:WAVeform:MODE {NORMal\|MAXimum\|RAW}` | Modo de lectura | `NORMal`, `MAXimum`, `RAW` |
| `:WAVeform:FORMat {BYTE\|WORD\|ASCii}` | Formato de datos | `BYTE`, `WORD`, `ASCii` |
| `:WAVeform:STARt <n>` | Punto de inicio de lectura | Entero |
| `:WAVeform:STOP <n>` | Punto final de lectura | Entero |

### Lectura de Datos

| Comando | Descripción | Respuesta |
|---|---|---|
| `:WAVeform:DATA?` | Leer datos de forma de onda | Datos binarios con encabezado TMC |
| `:WAVeform:PREamble?` | Leer preámbulo (metadatos) | 10 valores separados por coma |

### Modos de Lectura

| Modo | Descripción | Cuándo usar |
|---|---|---|
| `NORMal` | Lee los datos mostrados en pantalla | Lecturas rápidas |
| `MAXimum` | Lee la mayor cantidad de datos disponible | Análisis detallado |
| `RAW` | Lee la memoria completa de adquisición | Máxima resolución (requiere `:STOP` previo) |

### Formatos de Datos

| Formato | Descripción | Resolución | Velocidad |
|---|---|---|---|
| `BYTE` | 1 byte por punto (8 bits) | 8 bits | Rápido |
| `WORD` | 2 bytes por punto (16 bits, LSB first) | 12 bits efectivos | Medio |
| `ASCii` | Valores de texto separados por coma | Completa | Lento |

> **💡 Consejo:** Usar **`WORD`** para aprovechar la resolución de **12 bits** del ADC del DHO804.

### Tabla resumen

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:WAVeform:SOURce CHAN1` | `:WAV:SOUR CHAN1` | Fuente = CH1 |
| `:WAVeform:MODE NORMal` | `:WAV:MODE NORM` | Modo normal |
| `:WAVeform:FORMat WORD` | `:WAV:FORM WORD` | Formato 16 bits |
| `:WAVeform:STARt 1` | `:WAV:STAR 1` | Inicio en punto 1 |
| `:WAVeform:STOP 1000` | `:WAV:STOP 1000` | Fin en punto 1000 |
| `:WAVeform:DATA?` | `:WAV:DATA?` | Leer datos |
| `:WAVeform:PREamble?` | `:WAV:PRE?` | Leer preámbulo |

---

## Comandos de Medición

### Mediciones Automáticas

| Comando | Descripción |
|---|---|
| `:MEASure:ITEM <item>,<canal>` | Configurar una medición automática |
| `:MEASure:ITEM? <item>,<canal>` | Leer el valor de una medición |

### Ítems de Medición Disponibles

| Ítem | Descripción | Unidad |
|---|---|---|
| `VPP` | Voltaje pico a pico | V |
| `VMAX` | Voltaje máximo | V |
| `VMIN` | Voltaje mínimo | V |
| `VRMS` | Voltaje RMS (AC+DC) | V |
| `VAVerage` | Voltaje promedio | V |
| `VUPper` | Voltaje del nivel superior | V |
| `VLOWer` | Voltaje del nivel inferior | V |
| `VAMP` | Amplitud (VUPper - VLOWer) | V |
| `FREQuency` | Frecuencia | Hz |
| `PERiod` | Período | s |
| `RTIMe` | Tiempo de subida (rise time) | s |
| `FTIMe` | Tiempo de bajada (fall time) | s |
| `PWIDth` | Ancho de pulso positivo | s |
| `NWIDth` | Ancho de pulso negativo | s |
| `PDUTy` | Ciclo de trabajo positivo | % |
| `NDUTy` | Ciclo de trabajo negativo | % |
| `RPHase` | Fase relativa entre canales | ° |
| `OVERshoot` | Sobrepico | % |
| `PREShoot` | Pre-sobrepico | % |

### Ejemplos de Medición

| Comando | Descripción |
|---|---|
| `:MEAS:ITEM VPP,CHAN1` | Medir Vpp en CH1 |
| `:MEAS:ITEM? VPP,CHAN1` | Leer valor de Vpp en CH1 |
| `:MEAS:ITEM FREQ,CHAN1` | Medir frecuencia en CH1 |
| `:MEAS:ITEM? FREQ,CHAN1` | Leer valor de frecuencia en CH1 |
| `:MEAS:ITEM VRMS,CHAN2` | Medir Vrms en CH2 |
| `:MEAS:ITEM? RPH,CHAN1,CHAN2` | Medir fase CH1 vs CH2 |

### Limpiar Mediciones

| Comando | Descripción |
|---|---|
| `:MEASure:CLEar ALL` | Borrar todas las mediciones |
| `:MEASure:CLEar ITEM<n>` | Borrar una medición específica |

---

## Comandos de Display

### Captura de Pantalla

| Comando | Descripción | Respuesta |
|---|---|---|
| `:DISPlay:DATA?` | Capturar la pantalla como imagen BMP | Datos binarios BMP con encabezado TMC |

---

## Formato de Datos de Forma de Onda

### Encabezado TMC (IEEE 488.2 Block Header)

El formato de los datos devueltos por `:WAVeform:DATA?` sigue el estándar **TMC** (Test & Measurement Class):

```
#NXXXXXXX<datos_binarios>
```

| Componente | Descripción | Ejemplo |
|---|---|---|
| `#` | Carácter indicador de bloque | `#` |
| `N` | Número de dígitos en el campo de longitud | `9` |
| `XXXXXXX` | Longitud de datos en bytes (N dígitos) | `000002000` |
| `<datos>` | Datos binarios de la forma de onda | (bytes) |

**Ejemplo completo:**

```
#9000002000<2000 bytes de datos>
```

Esto significa:
- `9` → La longitud tiene 9 dígitos
- `000002000` → Los datos tienen 2000 bytes

### Preámbulo (:WAVeform:PREamble?)

La respuesta al comando `:WAVeform:PREamble?` contiene 10 valores separados por coma:

| Índice | Parámetro | Descripción |
|---|---|---|
| 0 | `format` | Formato de datos: 0=BYTE, 1=WORD, 2=ASCii |
| 1 | `type` | Tipo de adquisición: 0=NORMal, 1=MAXimum, 2=RAW |
| 2 | `points` | Número de puntos de datos |
| 3 | `count` | Promedio de conteo |
| 4 | `xincrement` | Incremento en X (tiempo entre muestras, en segundos) |
| 5 | `xorigin` | Origen en X (tiempo del primer punto, en segundos) |
| 6 | `xreference` | Referencia en X |
| 7 | `yincrement` | Incremento en Y (voltios por unidad de dato) |
| 8 | `yorigin` | Origen en Y (voltios) |
| 9 | `yreference` | Referencia en Y (valor del punto central) |

---

## Conversión de Datos a Voltaje

### Fórmula de Conversión

Para convertir los datos brutos de la forma de onda a voltaje:

```
Voltaje = (dato_bruto - yreference) × yincrement + yorigin
```

Donde:
- `dato_bruto` = valor leído del dato (entero)
- `yreference` = valor de referencia del preámbulo (índice 9)
- `yincrement` = incremento en Y del preámbulo (índice 7)
- `yorigin` = origen en Y del preámbulo (índice 8)

### Fórmula para eje temporal

```
Tiempo = dato_index × xincrement + xorigin
```

Donde:
- `dato_index` = índice del punto (0, 1, 2, ...)
- `xincrement` = incremento en X del preámbulo (índice 4)
- `xorigin` = origen en X del preámbulo (índice 5)

### Ejemplo Numérico

Supongamos los siguientes valores del preámbulo:

```
yincrement = 0.004       (4 mV por unidad)
yorigin    = 0.0         (0 V de origen)
yreference = 127         (punto central para BYTE)
```

Para un dato bruto de `200`:

```
Voltaje = (200 - 127) × 0.004 + 0.0
Voltaje = 73 × 0.004
Voltaje = 0.292 V
```

---

## Ejemplos en Python

### Instalación de dependencias

```bash
pip install pyvisa pyvisa-py
```

### Conexión básica

```python
import pyvisa

class RigolDHO804:
    """Driver básico para el osciloscopio Rigol DHO804."""

    def __init__(self, ip: str = '192.168.1.100'):
        self.rm = pyvisa.ResourceManager('@py')
        visa_string = f'TCPIP0::{ip}::inst0::INSTR'
        self.inst = self.rm.open_resource(visa_string)
        self.inst.timeout = 5000  # 5 segundos
        self.inst.read_termination = '\n'
        self.inst.write_termination = '\n'

    def idn(self) -> str:
        """Identificación del instrumento."""
        return self.inst.query('*IDN?')

    def write(self, cmd: str):
        """Enviar un comando."""
        self.inst.write(cmd)

    def query(self, cmd: str) -> str:
        """Enviar un comando y leer la respuesta."""
        return self.inst.query(cmd)

    def close(self):
        """Cerrar la conexión."""
        self.inst.close()
        self.rm.close()
```

### Uso:

```python
osc = RigolDHO804('192.168.1.100')
print(osc.idn())
# RIGOL TECHNOLOGIES,DHO804,DHO8A241234567,00.01.02.00.03
```

### Configurar canal

```python
def setup_channel(self, channel: int, scale: float,
                  coupling: str = 'DC', probe: float = 1.0):
    """
    Configurar un canal del osciloscopio.

    Args:
        channel: Número de canal (1-4)
        scale: Escala vertical en V/div
        coupling: 'AC', 'DC' o 'GND'
        probe: Factor de sonda (1, 10, 100)
    """
    self.write(f':CHAN{channel}:DISP ON')
    self.write(f':CHAN{channel}:COUP {coupling}')
    self.write(f':CHAN{channel}:SCAL {scale}')
    self.write(f':CHAN{channel}:PROB {probe}')
    self.write(f':CHAN{channel}:OFFS 0')

# Uso:
osc.setup_channel(1, scale=0.5, coupling='DC', probe=10)
osc.setup_channel(2, scale=1.0, coupling='AC', probe=1)
```

### Leer mediciones

```python
def measure_vpp(self, channel: int) -> float:
    """Medir voltaje pico a pico."""
    result = self.query(f':MEAS:ITEM? VPP,CHAN{channel}')
    return float(result)

def measure_frequency(self, channel: int) -> float:
    """Medir frecuencia."""
    result = self.query(f':MEAS:ITEM? FREQ,CHAN{channel}')
    return float(result)

def measure_vrms(self, channel: int) -> float:
    """Medir voltaje RMS."""
    result = self.query(f':MEAS:ITEM? VRMS,CHAN{channel}')
    return float(result)

def measure_phase(self, ch_source: int, ch_ref: int) -> float:
    """Medir fase relativa entre dos canales."""
    result = self.query(f':MEAS:ITEM? RPH,CHAN{ch_source},CHAN{ch_ref}')
    return float(result)

# Uso:
vpp = osc.measure_vpp(1)
freq = osc.measure_frequency(1)
vrms = osc.measure_vrms(2)
phase = osc.measure_phase(2, 1)

print(f"Vpp:  {vpp:.3f} V")
print(f"Freq: {freq:.1f} Hz")
print(f"Vrms: {vrms:.3f} V")
print(f"Fase: {phase:.1f}°")
```

### Capturar forma de onda

```python
import numpy as np
import struct

def capture_waveform(self, channel: int) -> tuple:
    """
    Capturar forma de onda completa de un canal.

    Returns:
        (tiempos, voltajes): Arrays de numpy con tiempo (s) y voltaje (V)
    """
    # Detener para lectura estable
    self.write(':STOP')

    # Configurar lectura
    self.write(f':WAV:SOUR CHAN{channel}')
    self.write(':WAV:MODE RAW')
    self.write(':WAV:FORM WORD')   # 12 bits de resolución

    # Leer preámbulo
    preamble = self.query(':WAV:PRE?')
    params = preamble.split(',')

    points     = int(params[2])
    xincrement = float(params[4])
    xorigin    = float(params[5])
    xreference = int(params[6])
    yincrement = float(params[7])
    yorigin    = float(params[8])
    yreference = int(params[9])

    # Configurar rango de puntos
    self.write(':WAV:STAR 1')
    self.write(f':WAV:STOP {points}')

    # Leer datos binarios
    raw_data = self.inst.query_binary_values(
        ':WAV:DATA?',
        datatype='h',            # signed short (16 bits)
        is_big_endian=False,     # Little-endian
        container=np.array
    )

    # Convertir a voltaje
    voltajes = (raw_data - yreference) * yincrement + yorigin

    # Generar eje temporal
    tiempos = np.arange(len(voltajes)) * xincrement + xorigin

    # Reanudar adquisición
    self.write(':RUN')

    return tiempos, voltajes

# Uso:
t, v = osc.capture_waveform(1)
print(f"Puntos capturados: {len(v)}")
print(f"Duración: {t[-1] - t[0]:.6f} s")
print(f"Vpp medido: {np.max(v) - np.min(v):.3f} V")
```

### Ejemplo completo: Diagrama de Bode

```python
import numpy as np
import time

def bode_sweep(osc, gen, f_start, f_stop, n_points):
    """
    Realizar un barrido de frecuencia para diagrama de Bode.

    Args:
        osc: Instancia de RigolDHO804
        gen: Instancia del generador (FY3200S u otro)
        f_start: Frecuencia inicial (Hz)
        f_stop: Frecuencia final (Hz)
        n_points: Número de puntos

    Returns:
        (frecuencias, magnitud_dB, fase_deg)
    """
    frecuencias = np.logspace(np.log10(f_start), np.log10(f_stop), n_points)
    magnitud_dB = []
    fase_deg = []

    for freq in frecuencias:
        # Configurar generador
        gen.set_frequency(1, freq)
        time.sleep(0.5)  # Esperar estabilización

        # Medir Vin (CH1) y Vout (CH2)
        vin = osc.measure_vpp(1)
        vout = osc.measure_vpp(2)

        # Calcular magnitud en dB
        if vin > 0:
            mag = 20 * np.log10(vout / vin)
        else:
            mag = -100  # Valor por defecto si Vin = 0

        # Medir fase
        phase = osc.measure_phase(2, 1)

        magnitud_dB.append(mag)
        fase_deg.append(phase)

        print(f"f={freq:10.1f} Hz | Vin={vin:.3f}V | "
              f"Vout={vout:.3f}V | Mag={mag:.1f}dB | Fase={phase:.1f}°")

    return frecuencias, np.array(magnitud_dB), np.array(fase_deg)
```

---

## Consejos y Buenas Prácticas

### Rendimiento

| Consejo | Descripción |
|---|---|
| **Usar WORD** | Usar formato `WORD` en lugar de `BYTE` para aprovechar los 12 bits del ADC |
| **STOP antes de RAW** | Siempre ejecutar `:STOP` antes de leer en modo `RAW` |
| **Timeout adecuado** | Configurar timeout de al menos 5 s para lecturas grandes |
| **NORMal para mediciones** | Usar modo `NORMal` para mediciones rápidas (Vpp, freq) |

### Estabilidad

| Consejo | Descripción |
|---|---|
| **Esperar después de cambios** | Esperar ≥200 ms después de cambiar escala o timebase |
| **`*OPC?` después de comandos** | Usar `*OPC?` para sincronizar operaciones largas |
| **Auto-escala manual** | No confiar en `:AUToscale` para mediciones precisas |
| **Verificar trigger** | Verificar que el trigger se está disparando antes de medir |

### Comunicación de Red

| Consejo | Descripción |
|---|---|
| **IP estática** | Usar IP estática para evitar cambios de dirección |
| **Cable directo** | Conectar el osciloscopio directamente al PC o a un switch dedicado |
| **Firewall** | Verificar que el firewall no bloquee el puerto 5025 |
| **Un cliente** | Solo una conexión VISA activa a la vez |

---

## Referencias

| Recurso | Descripción |
|---|---|
| **Rigol DHO800 Programming Guide** | Manual oficial de programación SCPI (disponible en rigol.com) |
| **IEEE 488.2** | Estándar de comunicación para instrumentos programables |
| **pyvisa Documentation** | [https://pyvisa.readthedocs.io/](https://pyvisa.readthedocs.io/) |
| **Rigol Community** | [https://community.rigol.com/](https://community.rigol.com/) |

---

*Documentación del protocolo Rigol DHO804 — Bode Plot v1.0*
