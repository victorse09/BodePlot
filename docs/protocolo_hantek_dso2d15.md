# Protocolo SCPI — Hantek DSO2D15

> **Documentación completa del protocolo SCPI para el osciloscopio digital Hantek DSO2D15 con generador de forma de onda arbitraria (AWG) integrado.**

---

## 📋 Tabla de Contenidos

- [Información General](#información-general)
- [Conexión USB (USBTMC)](#conexión-usb-usbtmc)
- [Configuración de Reglas udev](#configuración-de-reglas-udev)
- [Comandos de Identificación](#comandos-de-identificación)
- [Comandos de Canal](#comandos-de-canal)
- [Comandos de Base de Tiempo](#comandos-de-base-de-tiempo)
- [Comandos de Trigger](#comandos-de-trigger)
- [Comandos de Adquisición](#comandos-de-adquisición)
- [Comandos de Forma de Onda](#comandos-de-forma-de-onda)
- [Comandos de Medición](#comandos-de-medición)
- [Comandos del AWG (Generador de Señales)](#comandos-del-awg-generador-de-señales)
- [Especificaciones del AWG](#especificaciones-del-awg)
- [Ejemplos en Python](#ejemplos-en-python)
- [Consejos y Limitaciones](#consejos-y-limitaciones)
- [Referencias](#referencias)

---

## Información General

| Parámetro | Valor |
|---|---|
| **Fabricante** | Hantek |
| **Modelo** | DSO2D15 |
| **Tipo** | Osciloscopio digital de 2 canales + AWG integrado |
| **Ancho de banda** | 150 MHz |
| **Frecuencia de muestreo** | 1 GSa/s |
| **Profundidad de memoria** | 8 Mpts |
| **Resolución ADC** | 8 bits |
| **Canales analógicos** | 2 |
| **AWG integrado** | 1 canal, 25 MHz |
| **Pantalla** | 7" TFT, 800×480 px |
| **Interfaz** | USB 2.0 (USBTMC) |
| **Protocolo** | SCPI sobre USBTMC |

---

## Conexión USB (USBTMC)

### Identificadores USB

| Parámetro | Valor |
|---|---|
| **Vendor ID (VID)** | `04b4` (Cypress Semiconductor) |
| **Product ID (PID)** | `fd10` |
| **Clase USB** | USBTMC (USB Test & Measurement Class) |
| **String VISA** | `USB0::0x04B4::0xFD10::SERIAL::INSTR` |

### Verificar Conexión USB

```bash
# Ver dispositivos USB conectados
lsusb | grep 04b4
# Bus 001 Device 005: ID 04b4:fd10 Cypress Semiconductor Corp.

# Verificar que el driver USBTMC se cargó
dmesg | grep -i usbtmc

# Ver recurso VISA disponible
python3 -c "import pyvisa; rm = pyvisa.ResourceManager('@py'); print(rm.list_resources())"
```

### String VISA

El string VISA para el DSO2D15 tiene el formato:

```
USB0::0x04B4::0xFD10::<serial_number>::INSTR
```

> **Nota:** Si el número de serie no es detectado, puede usar el formato sin número de serie o con `::0::INSTR`.

---

## Configuración de Reglas udev

Para acceder al DSO2D15 por USB sin necesidad de permisos de root, es necesario configurar reglas udev.

### Instalación Automática

```bash
# Usar el script incluido en el proyecto
sudo bash setup_udev.sh
```

### Instalación Manual

```bash
# Crear archivo de reglas
sudo nano /etc/udev/rules.d/99-bodeplot-instruments.rules
```

Contenido del archivo:

```udev
# Hantek DSO2D15 — Osciloscopio USB (USBTMC)
SUBSYSTEM=="usb", ATTR{idVendor}=="04b4", ATTR{idProduct}=="fd10", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Hantek DSO2D15 — Interfaz USBTMC alternativa
SUBSYSTEM=="usb", ATTR{idVendor}=="04b5", ATTR{idProduct}=="fd10", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Regla genérica para USBTMC
SUBSYSTEM=="usb", ATTR{bInterfaceClass}=="fe", ATTR{bInterfaceSubClass}=="03", MODE="0666", GROUP="plugdev", TAG+="uaccess"
```

### Aplicar Reglas

```bash
# Recargar reglas udev
sudo udevadm control --reload-rules
sudo udevadm trigger

# Agregar usuario al grupo plugdev
sudo usermod -aG plugdev $USER

# IMPORTANTE: Cerrar sesión y volver a iniciar
# Luego reconectar el dispositivo USB
```

### Verificar Permisos

```bash
# Verificar grupo plugdev
groups $USER | grep plugdev

# Verificar permisos del dispositivo
ls -la /dev/usbtmc*
```

---

## Comandos de Identificación

| Comando | Descripción | Respuesta Ejemplo |
|---|---|---|
| `*IDN?` | Identificación del instrumento | `Hantek,DSO2D15,CN2345678,1.0.0` |
| `*RST` | Reset a configuración de fábrica | — |
| `*OPC?` | Consulta de operación completada | `1` |
| `*CLS` | Limpiar registro de estado | — |

---

## Comandos de Canal

### Límite de Ancho de Banda

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:BWLimit {ON\|OFF}` | Activar/desactivar límite BW (20 MHz) | `ON`, `OFF` |
| `:CHANnel<n>:BWLimit?` | Consultar estado BWLimit | `ON` o `OFF` |

### Acoplamiento

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:COUPling {AC\|DC\|GND}` | Configurar acoplamiento | `AC`, `DC`, `GND` |
| `:CHANnel<n>:COUPling?` | Consultar acoplamiento | `AC`, `DC`, `GND` |

### Rango Vertical

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:RANGe <valor>` | Rango vertical completo (V) | Valor en voltios |
| `:CHANnel<n>:RANGe?` | Consultar rango vertical | Valor actual |

> **Nota:** El rango es el voltaje total de la pantalla (8 divisiones). Por ejemplo, un rango de 8 V equivale a 1 V/div.

### Offset Vertical

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:OFFSet <valor>` | Configurar offset vertical (V) | Valor en voltios |
| `:CHANnel<n>:OFFSet?` | Consultar offset vertical | Valor actual |

### Visualización de Canal

| Comando | Descripción | Valores |
|---|---|---|
| `:CHANnel<n>:DISPlay {ON\|OFF}` | Activar/desactivar canal | `ON`, `OFF`, `1`, `0` |
| `:CHANnel<n>:DISPlay?` | Consultar estado del canal | `ON` o `OFF` |

### Tabla Resumen de Comandos de Canal

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:CHANnel1:BWLimit ON` | `:CHAN1:BWL ON` | BW limit 20 MHz en CH1 |
| `:CHANnel1:COUPling DC` | `:CHAN1:COUP DC` | Acoplamiento DC en CH1 |
| `:CHANnel1:RANGe 8` | `:CHAN1:RANG 8` | Rango 8 V (1 V/div) en CH1 |
| `:CHANnel1:OFFSet 0` | `:CHAN1:OFFS 0` | Sin offset en CH1 |
| `:CHANnel2:DISPlay ON` | `:CHAN2:DISP ON` | Activar CH2 |

---

## Comandos de Base de Tiempo

### Escala Horizontal

| Comando | Descripción | Valores |
|---|---|---|
| `:TIMebase:SCALe <valor>` | Configurar tiempo/div | Valor en segundos |
| `:TIMebase:SCALe?` | Consultar tiempo/div | Valor actual |

### Posición Horizontal

| Comando | Descripción | Valores |
|---|---|---|
| `:TIMebase:POSition <valor>` | Configurar posición horizontal | Valor en segundos |
| `:TIMebase:POSition?` | Consultar posición horizontal | Valor actual |

### Tabla Resumen

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:TIMebase:SCALe 0.001` | `:TIM:SCAL 0.001` | 1 ms/div |
| `:TIMebase:SCALe 0.000001` | `:TIM:SCAL 1e-6` | 1 µs/div |
| `:TIMebase:POSition 0` | `:TIM:POS 0` | Sin desplazamiento horizontal |

---

## Comandos de Trigger

### Modo de Trigger

| Comando | Descripción | Valores |
|---|---|---|
| `:TRIGger:MODE {EDGE\|PULSe\|VIDeo}` | Tipo de trigger | `EDGE`, `PULSe`, `VIDeo` |
| `:TRIGger:MODE?` | Consultar tipo de trigger | Valor actual |

### Sweep (Modo de Disparo)

| Comando | Descripción | Valores |
|---|---|---|
| `:TRIGger:SWEep {AUTO\|NORMal\|SINGle}` | Modo de barrido del trigger | `AUTO`, `NORMal`, `SINGle` |
| `:TRIGger:SWEep?` | Consultar modo de barrido | Valor actual |

| Modo | Descripción |
|---|---|
| `AUTO` | Adquiere continuamente, incluso sin trigger válido |
| `NORMal` | Solo adquiere cuando se cumple la condición de trigger |
| `SINGle` | Adquiere una sola vez al detectar trigger |

### Trigger de Flanco (Edge)

| Comando | Descripción | Valores |
|---|---|---|
| `:TRIGger:EDGe:SOURce {CHAN1\|CHAN2}` | Fuente del trigger | `CHAN1`, `CHAN2` |
| `:TRIGger:EDGe:SOURce?` | Consultar fuente | Valor actual |
| `:TRIGger:EDGe:SLOPe {POSitive\|NEGative}` | Pendiente del flanco | `POSitive`, `NEGative` |
| `:TRIGger:EDGe:SLOPe?` | Consultar pendiente | Valor actual |
| `:TRIGger:EDGe:LEVel <valor>` | Nivel de trigger (V) | Valor en voltios |
| `:TRIGger:EDGe:LEVel?` | Consultar nivel | Valor actual |

### Tabla Resumen

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:TRIGger:MODE EDGE` | `:TRIG:MODE EDGE` | Trigger por flanco |
| `:TRIGger:SWEep AUTO` | `:TRIG:SWE AUTO` | Modo automático |
| `:TRIGger:EDGe:SOURce CHAN1` | `:TRIG:EDGE:SOUR CHAN1` | Trigger en CH1 |
| `:TRIGger:EDGe:SLOPe POSitive` | `:TRIG:EDGE:SLOP POS` | Flanco de subida |
| `:TRIGger:EDGe:LEVel 0` | `:TRIG:EDGE:LEV 0` | Nivel en 0 V |

---

## Comandos de Adquisición

### Control de Ejecución

| Comando | Descripción |
|---|---|
| `:RUN` | Iniciar adquisición continua |
| `:STOP` | Detener la adquisición |

### Configuración de Adquisición

| Comando | Descripción | Valores |
|---|---|---|
| `:ACQuire:TYPE {NORMal\|AVERage\|PEAKdetect}` | Modo de adquisición | `NORMal`, `AVERage`, `PEAKdetect` |
| `:ACQuire:TYPE?` | Consultar modo | Valor actual |
| `:ACQuire:POINts <valor>` | Número de puntos de adquisición | Entero |
| `:ACQuire:POINts?` | Consultar puntos | Valor actual |
| `:ACQuire:SRATe?` | Consultar frecuencia de muestreo | Valor en Sa/s |

### Modos de Adquisición

| Modo | Descripción |
|---|---|
| `NORMal` | Muestreo estándar sin procesamiento adicional |
| `AVERage` | Promedio de múltiples adquisiciones para reducir ruido |
| `PEAKdetect` | Detecta valores pico para capturar glitches |

### Tabla Resumen

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:RUN` | `:RUN` | Iniciar adquisición |
| `:STOP` | `:STOP` | Detener adquisición |
| `:ACQuire:TYPE NORMal` | `:ACQ:TYPE NORM` | Modo normal |
| `:ACQuire:TYPE AVERage` | `:ACQ:TYPE AVER` | Modo promedio |
| `:ACQuire:POINts?` | `:ACQ:POIN?` | Consultar puntos |
| `:ACQuire:SRATe?` | `:ACQ:SRAT?` | Consultar frecuencia de muestreo |

---

## Comandos de Forma de Onda

### Configuración de Lectura

| Comando | Descripción | Valores |
|---|---|---|
| `:WAVeform:SOURce {CHAN1\|CHAN2}` | Seleccionar canal fuente | `CHAN1`, `CHAN2` |
| `:WAVeform:SOURce?` | Consultar canal fuente | Valor actual |
| `:WAVeform:FORMat {BYTE\|ASCii}` | Formato de datos | `BYTE`, `ASCii` |
| `:WAVeform:FORMat?` | Consultar formato | Valor actual |

### Lectura de Datos

| Comando | Descripción | Respuesta |
|---|---|---|
| `:WAVeform:DATA?` | Leer datos de forma de onda | Datos binarios/ASCII |

### Formatos de Datos

| Formato | Descripción | Resolución |
|---|---|---|
| `BYTE` | 1 byte por punto (8 bits) | 8 bits (resolución nativa del ADC) |
| `ASCii` | Valores de texto separados por coma | Completa |

> **Nota:** El DSO2D15 tiene un ADC de 8 bits, por lo que el formato `BYTE` aprovecha la resolución completa del instrumento.

### Tabla Resumen

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:WAVeform:SOURce CHAN1` | `:WAV:SOUR CHAN1` | Fuente = CH1 |
| `:WAVeform:FORMat BYTE` | `:WAV:FORM BYTE` | Formato 8 bits |
| `:WAVeform:DATA?` | `:WAV:DATA?` | Leer datos |

---

## Comandos de Medición

### Mediciones Automáticas

| Comando | Descripción |
|---|---|
| `:MEASure:CHANnel<n>:ITEM <item>` | Configurar una medición automática |
| `:MEASure:CHANnel<n>:ITEM? <item>` | Leer el valor de una medición |

### Ítems de Medición Disponibles

| Ítem | Descripción | Unidad |
|---|---|---|
| `VPP` | Voltaje pico a pico | V |
| `VMAX` | Voltaje máximo | V |
| `VMIN` | Voltaje mínimo | V |
| `VRMS` | Voltaje RMS | V |
| `VAVerage` | Voltaje promedio | V |
| `VAMP` | Amplitud | V |
| `FREQuency` | Frecuencia | Hz |
| `PERiod` | Período | s |
| `RTIMe` | Tiempo de subida | s |
| `FTIMe` | Tiempo de bajada | s |
| `PWIDth` | Ancho de pulso positivo | s |
| `NWIDth` | Ancho de pulso negativo | s |
| `PDUTy` | Ciclo de trabajo positivo | % |
| `NDUTy` | Ciclo de trabajo negativo | % |

### Tabla Resumen de Mediciones

| Comando | Forma Corta | Descripción |
|---|---|---|
| `:MEAS:CHAN1:ITEM VPP` | — | Configurar medición Vpp en CH1 |
| `:MEAS:CHAN1:ITEM? VPP` | — | Leer Vpp de CH1 |
| `:MEAS:CHAN2:ITEM? FREQ` | — | Leer frecuencia de CH2 |
| `:MEAS:CHAN1:ITEM? VRMS` | — | Leer Vrms de CH1 |

> **Nota:** La sintaxis de medición del Hantek usa `:MEASure:CHANnel<n>:ITEM` en lugar del formato Rigol `:MEASure:ITEM <item>,<canal>`. Verificar con tu firmware específico.

---

## Comandos del AWG (Generador de Señales)

El Hantek DSO2D15 incluye un **generador de forma de onda arbitraria (AWG)** integrado de 25 MHz.

### Forma de Onda

| Comando | Descripción | Valores |
|---|---|---|
| `:SOURce:FUNCtion {SINE\|SQUare\|RAMP\|PULSe\|NOISe\|DC\|ARBitrary}` | Tipo de forma de onda | Ver tabla abajo |
| `:SOURce:FUNCtion?` | Consultar forma de onda actual | Valor actual |

### Formas de Onda Disponibles

| Valor | Forma de Onda | Descripción |
|---|---|---|
| `SINE` | Senoidal | Onda senoidal estándar |
| `SQUare` | Cuadrada | Onda cuadrada con duty ajustable |
| `RAMP` | Rampa | Onda triangular/diente de sierra |
| `PULSe` | Pulso | Pulso con ancho configurable |
| `NOISe` | Ruido | Ruido blanco aleatorio |
| `DC` | Corriente continua | Voltaje DC constante |
| `ARBitrary` | Arbitraria | Forma de onda definida por el usuario |

> **Nota:** El Hantek DSO2D15 incluye más de **160 formas de onda predefinidas** accesibles desde el panel frontal.

### Frecuencia

| Comando | Descripción | Rango |
|---|---|---|
| `:SOURce:FREQuency <valor>` | Configurar frecuencia (Hz) | 0.1 Hz – 25 MHz |
| `:SOURce:FREQuency?` | Consultar frecuencia | Valor actual |

### Amplitud

| Comando | Descripción | Rango |
|---|---|---|
| `:SOURce:VOLTage <valor>` | Configurar amplitud Vpp | 0 – 6 Vpp (alta impedancia) |
| `:SOURce:VOLTage?` | Consultar amplitud | Valor actual |

### Offset DC

| Comando | Descripción | Rango |
|---|---|---|
| `:SOURce:VOLTage:OFFSet <valor>` | Configurar offset DC (V) | -3 V – +3 V |
| `:SOURce:VOLTage:OFFSet?` | Consultar offset DC | Valor actual |

### Control de Salida

| Comando | Descripción | Valores |
|---|---|---|
| `:OUTPut {ON\|OFF}` | Activar/desactivar salida AWG | `ON`, `OFF`, `1`, `0` |
| `:OUTPut?` | Consultar estado de salida | `ON` o `OFF` |

### Tabla Resumen de Comandos AWG

| Comando | Forma Corta | Ejemplo |
|---|---|---|
| `:SOURce:FUNCtion SINE` | `:SOUR:FUNC SINE` | Onda senoidal |
| `:SOURce:FUNCtion SQUare` | `:SOUR:FUNC SQU` | Onda cuadrada |
| `:SOURce:FREQuency 1000` | `:SOUR:FREQ 1000` | 1 kHz |
| `:SOURce:FREQuency 1e6` | `:SOUR:FREQ 1e6` | 1 MHz |
| `:SOURce:VOLTage 2` | `:SOUR:VOLT 2` | 2 Vpp |
| `:SOURce:VOLTage:OFFSet 0` | `:SOUR:VOLT:OFFS 0` | Sin offset |
| `:OUTPut ON` | `:OUTP ON` | Activar salida |
| `:OUTPut OFF` | `:OUTP OFF` | Desactivar salida |

---

## Especificaciones del AWG

| Parámetro | Valor |
|---|---|
| **Canales** | 1 |
| **Frecuencia máxima** | 25 MHz |
| **Frecuencia de muestreo DAC** | 200 MSa/s |
| **Resolución DAC** | 8 bits |
| **Amplitud máxima** | 6 Vpp (alta impedancia) / 3 Vpp (50 Ω) |
| **Impedancia de salida** | 50 Ω |
| **Offset DC** | -3 V a +3 V |
| **Formas de onda predefinidas** | 160+ |
| **Formas de onda estándar** | Sine, Square, Ramp, Pulse, Noise, DC |
| **Resolución de frecuencia** | 0.1 Hz |

### Límites de Frecuencia por Forma de Onda

| Forma de Onda | Frecuencia Máxima |
|---|---|
| Senoidal (Sine) | 25 MHz |
| Cuadrada (Square) | 15 MHz |
| Rampa (Ramp) | 1 MHz |
| Pulso (Pulse) | 15 MHz |
| Arbitraria (ARB) | 10 MHz |

---

## Ejemplos en Python

### Instalación de dependencias

```bash
pip install pyvisa pyvisa-py pyusb
```

### Conexión básica

```python
import pyvisa

class HantekDSO2D15:
    """Driver básico para el osciloscopio Hantek DSO2D15."""

    def __init__(self):
        self.rm = pyvisa.ResourceManager('@py')

        # Buscar el DSO2D15 entre los recursos disponibles
        resources = self.rm.list_resources()
        usb_resources = [r for r in resources if 'USB' in r and '04B4' in r.upper()]

        if not usb_resources:
            raise ConnectionError(
                "Hantek DSO2D15 no encontrado. Verifica la conexión USB y las reglas udev."
            )

        self.inst = self.rm.open_resource(usb_resources[0])
        self.inst.timeout = 5000  # 5 segundos

    def idn(self) -> str:
        """Identificación del instrumento."""
        return self.inst.query('*IDN?')

    def write(self, cmd: str):
        """Enviar un comando."""
        self.inst.write(cmd)

    def query(self, cmd: str) -> str:
        """Enviar un comando y leer la respuesta."""
        return self.inst.query(cmd).strip()

    def close(self):
        """Cerrar la conexión."""
        self.inst.close()
        self.rm.close()
```

### Uso:

```python
osc = HantekDSO2D15()
print(osc.idn())
# Hantek,DSO2D15,CN2345678,1.0.0
```

### Configurar canal y trigger

```python
def setup_measurement(self, channel: int = 1, coupling: str = 'DC'):
    """Configurar un canal para medición."""
    self.write(f':CHAN{channel}:DISP ON')
    self.write(f':CHAN{channel}:COUP {coupling}')
    self.write(f':CHAN{channel}:OFFS 0')

    # Configurar trigger
    self.write(':TRIG:MODE EDGE')
    self.write(':TRIG:SWE AUTO')
    self.write(f':TRIG:EDGE:SOUR CHAN{channel}')
    self.write(':TRIG:EDGE:SLOP POS')
    self.write(':TRIG:EDGE:LEV 0')

# Uso:
osc.setup_measurement(channel=1, coupling='DC')
```

### Leer mediciones

```python
def measure_vpp(self, channel: int) -> float:
    """Medir voltaje pico a pico."""
    result = self.query(f':MEAS:CHAN{channel}:ITEM? VPP')
    return float(result)

def measure_frequency(self, channel: int) -> float:
    """Medir frecuencia."""
    result = self.query(f':MEAS:CHAN{channel}:ITEM? FREQ')
    return float(result)

def measure_vrms(self, channel: int) -> float:
    """Medir voltaje RMS."""
    result = self.query(f':MEAS:CHAN{channel}:ITEM? VRMS')
    return float(result)

# Uso:
vpp = osc.measure_vpp(1)
freq = osc.measure_frequency(1)
print(f"Vpp:  {vpp:.3f} V")
print(f"Freq: {freq:.1f} Hz")
```

### Controlar el AWG

```python
def setup_awg(self, function: str = 'SINE', frequency: float = 1000,
              amplitude: float = 2.0, offset: float = 0.0):
    """
    Configurar el generador de señales integrado (AWG).

    Args:
        function: Tipo de onda ('SINE', 'SQU', 'RAMP', 'PULS', etc.)
        frequency: Frecuencia en Hz
        amplitude: Amplitud en Vpp
        offset: Offset DC en V
    """
    self.write(f':SOUR:FUNC {function}')
    self.write(f':SOUR:FREQ {frequency}')
    self.write(f':SOUR:VOLT {amplitude}')
    self.write(f':SOUR:VOLT:OFFS {offset}')

def awg_output(self, enabled: bool):
    """Activar o desactivar la salida del AWG."""
    state = 'ON' if enabled else 'OFF'
    self.write(f':OUTP {state}')

# Uso:
osc.setup_awg(
    function='SINE',
    frequency=10000,    # 10 kHz
    amplitude=2.0,      # 2 Vpp
    offset=0.0          # Sin offset
)
osc.awg_output(True)    # Activar salida
```

### Ejemplo completo: AWG + Medición

```python
import time

def test_awg_and_measure():
    """Ejemplo: Generar señal con AWG y medirla con el osciloscopio."""

    osc = HantekDSO2D15()
    print(f"Conectado: {osc.idn()}")

    # Configurar CH1 para medición
    osc.write(':CHAN1:DISP ON')
    osc.write(':CHAN1:COUP DC')
    osc.write(':CHAN1:RANG 8')      # 1 V/div
    osc.write(':CHAN1:OFFS 0')

    # Configurar base de tiempo
    osc.write(':TIM:SCAL 0.0001')   # 100 µs/div

    # Configurar trigger
    osc.write(':TRIG:MODE EDGE')
    osc.write(':TRIG:SWE AUTO')
    osc.write(':TRIG:EDGE:SOUR CHAN1')
    osc.write(':TRIG:EDGE:SLOP POS')
    osc.write(':TRIG:EDGE:LEV 0')

    # Configurar AWG: Senoidal 1 kHz, 2 Vpp
    osc.write(':SOUR:FUNC SINE')
    osc.write(':SOUR:FREQ 1000')
    osc.write(':SOUR:VOLT 2')
    osc.write(':SOUR:VOLT:OFFS 0')
    osc.write(':OUTP ON')

    # Esperar estabilización
    time.sleep(1.0)

    # Iniciar adquisición
    osc.write(':RUN')
    time.sleep(0.5)

    # Leer mediciones
    vpp = osc.measure_vpp(1)
    freq = osc.measure_frequency(1)
    vrms = osc.measure_vrms(1)

    print(f"\n--- Mediciones ---")
    print(f"  Vpp:       {vpp:.3f} V")
    print(f"  Frecuencia: {freq:.1f} Hz")
    print(f"  Vrms:      {vrms:.3f} V")

    # Desactivar AWG
    osc.write(':OUTP OFF')
    osc.close()

if __name__ == '__main__':
    test_awg_and_measure()
```

### Capturar forma de onda

```python
import numpy as np

def capture_waveform(self, channel: int) -> tuple:
    """
    Capturar forma de onda de un canal.

    Returns:
        (datos_brutos,): Array de numpy con los datos brutos (8 bits)
    """
    # Configurar lectura
    self.write(f':WAV:SOUR CHAN{channel}')
    self.write(':WAV:FORM BYTE')

    # Leer datos binarios
    raw_data = self.inst.query_binary_values(
        ':WAV:DATA?',
        datatype='B',            # unsigned byte
        is_big_endian=False,
        container=np.array
    )

    return raw_data

# Uso:
data = osc.capture_waveform(1)
print(f"Puntos capturados: {len(data)}")
print(f"Valor mín: {data.min()}, Valor máx: {data.max()}")
```

---

## Consejos y Limitaciones

### Comunicación USBTMC

| Consejo | Descripción |
|---|---|
| **Reglas udev** | Es imprescindible configurar las reglas udev antes de usar el instrumento |
| **Reconexión** | Si la comunicación se pierde, desconectar y reconectar el cable USB |
| **Un cliente** | Solo una conexión VISA activa a la vez |
| **Timeout** | Usar timeout de al menos 5 s para lecturas de forma de onda |
| **pyusb requerido** | El backend pyvisa-py necesita `pyusb` para comunicación USBTMC |

### Limitaciones Conocidas

| Limitación | Descripción |
|---|---|
| **Resolución 8 bits** | El ADC es de 8 bits, menor resolución que osciloscopios de 12 bits |
| **2 canales** | Solo 2 canales analógicos (vs. 4 del Rigol DHO804) |
| **SCPI parcial** | No todos los comandos SCPI estándar están implementados |
| **Firmware** | El comportamiento puede variar entre versiones de firmware |
| **Velocidad USB** | USB 2.0 puede limitar la velocidad de transferencia de datos |
| **AWG y osciloscopio** | El AWG comparte el bus USB con el osciloscopio, lo que puede afectar rendimiento |

### Diferencias con el Rigol DHO804

| Característica | Hantek DSO2D15 | Rigol DHO804 |
|---|---|---|
| **Conexión** | USB (USBTMC) | LAN (TCP/IP) |
| **Canales** | 2 | 4 |
| **Resolución ADC** | 8 bits | 12 bits |
| **Ancho de banda** | 150 MHz | 70 MHz |
| **AWG integrado** | Sí (25 MHz) | No |
| **Formato WAV** | BYTE, ASCii | BYTE, WORD, ASCii |
| **Medición sintaxis** | `:MEAS:CHAN<n>:ITEM` | `:MEAS:ITEM <item>,<canal>` |

---

## Referencias

| Recurso | Descripción |
|---|---|
| **Hantek DSO2D15 User Manual** | Manual de usuario del osciloscopio (incluido con el equipo) |
| **Hantek Website** | [https://www.hantek.com/](https://www.hantek.com/) |
| **pyvisa Documentation** | [https://pyvisa.readthedocs.io/](https://pyvisa.readthedocs.io/) |
| **USBTMC Specification** | USB Test & Measurement Class specification |
| **python-usbtmc** | [https://github.com/python-ivi/python-usbtmc](https://github.com/python-ivi/python-usbtmc) |

---

*Documentación del protocolo Hantek DSO2D15 — Bode Plot v1.0*
