# Bode Plot v1.0

> **Aplicación de escritorio para análisis de respuesta en frecuencia (Diagrama de Bode) con control automatizado de instrumentos de laboratorio.**

---

## 📋 Tabla de Contenidos

- [Descripción](#descripción)
- [Características](#características)
- [Requisitos del Sistema](#requisitos-del-sistema)
- [Instalación](#instalación)
- [Guía de Uso](#guía-de-uso)
- [Instrumentos Soportados](#instrumentos-soportados)
- [Arquitectura de Plugins](#arquitectura-de-plugins)
- [Capturas de Pantalla](#capturas-de-pantalla)
- [Solución de Problemas](#solución-de-problemas)
- [Licencia](#licencia)

---

## Descripción

**Bode Plot v1.0** es una aplicación de escritorio desarrollada en Python con PyQt6, diseñada para automatizar la generación de **diagramas de Bode** (magnitud y fase) de circuitos electrónicos. La aplicación controla de forma coordinada un **generador de funciones** y un **osciloscopio**, realizando barridos de frecuencia y capturando las mediciones automáticamente.

### ¿Qué es un Diagrama de Bode?

Un diagrama de Bode muestra la respuesta en frecuencia de un sistema en dos gráficas:

- **Magnitud** (dB) vs. Frecuencia (Hz) — escala logarítmica
- **Fase** (°) vs. Frecuencia (Hz) — escala logarítmica

Esto permite caracterizar filtros, amplificadores y cualquier circuito con respuesta dependiente de la frecuencia.

---

## Características

| Característica | Descripción |
|---|---|
| **Barrido automático** | Configura frecuencia inicial, final y número de puntos (escala lineal o logarítmica) |
| **Control de generador** | Configuración de forma de onda, amplitud, offset y frecuencia |
| **Lectura de osciloscopio** | Captura automática de Vpp, Vrms, frecuencia y fase |
| **Gráficos en tiempo real** | Visualización del diagrama de Bode durante el barrido con Matplotlib |
| **Exportación de datos** | Guardar resultados en CSV para análisis posterior |
| **Sistema de plugins** | Arquitectura extensible para agregar nuevos instrumentos |
| **AWG integrado** | Control del generador de forma de onda arbitraria (AWG) del Hantek DSO2D15 |
| **Interfaz por pestañas** | Organización clara: Conexión, Generador, Osciloscopio, Bode, AWG |
| **Detección automática** | Detección de instrumentos USB y búsqueda en red (LAN/mDNS) |
| **Multi-protocolo** | Soporte para Serial (RS-232), USBTMC y TCP/IP (SCPI) |

---

## Requisitos del Sistema

### Sistema Operativo

| Componente | Versión Mínima |
|---|---|
| **Sistema Operativo** | Linux Mint 22.3 (Wilma) o compatible Ubuntu/Debian |
| **Python** | 3.10 o superior |
| **pip** | 22.0 o superior |

> **Nota:** La aplicación ha sido desarrollada y probada en Linux Mint 22.3. Debería funcionar en cualquier distribución basada en Debian/Ubuntu con Python 3.10+.

### Paquetes del Sistema

```bash
# Paquetes necesarios del sistema
sudo apt install python3 python3-venv python3-pip
```

### Dependencias Python

Las dependencias se instalan automáticamente al ejecutar `run.sh`. El archivo `requirements.txt` incluye:

| Paquete | Versión | Propósito |
|---|---|---|
| `PyQt6` | ≥ 6.5 | Interfaz gráfica de usuario |
| `pyserial` | ≥ 3.5 | Comunicación serial (FY3200S) |
| `pyvisa` | ≥ 1.14 | Framework VISA para instrumentos |
| `pyvisa-py` | ≥ 0.7 | Backend VISA puro en Python |
| `pyusb` | ≥ 1.2 | Comunicación USB directa |
| `numpy` | ≥ 1.24 | Cálculo numérico |
| `scipy` | ≥ 1.10 | Procesamiento de señales |
| `matplotlib` | ≥ 3.7 | Visualización de gráficos |
| `zeroconf` | ≥ 0.131 | Descubrimiento de dispositivos en red (mDNS) |

### Hardware Soportado

- **Generador de funciones:** FeelTech FY3200S (USB-Serial) o AWG integrado del Hantek DSO2D15
- **Osciloscopio:** Rigol DHO804 (LAN) o Hantek DSO2D15 (USB)

---

## Instalación

### Paso 1: Clonar o descargar el proyecto

```bash
# Si tienes el proyecto en un repositorio git:
git clone <url-del-repositorio> ~/Documentos/Electronica/Bode

# O simplemente copia la carpeta del proyecto a la ubicación deseada
```

### Paso 2: Configurar reglas udev (solo una vez)

Este paso es necesario para que Linux permita acceder a los instrumentos USB sin permisos de root.

```bash
cd ~/Documentos/Electronica/Bode
sudo bash setup_udev.sh
```

El script `setup_udev.sh` realiza lo siguiente:

1. Crea el archivo `/etc/udev/rules.d/99-bodeplot-instruments.rules` con reglas para:
   - **Hantek DSO2D15** (VID: `04b4`, PID: `fd10`) — Osciloscopio USBTMC
   - **FeelTech FY3200S** (VID: `1a86`, PID: `7523`) — Generador USB-Serial (CH340)
   - Regla genérica para dispositivos **USBTMC**
2. Recarga las reglas udev (`udevadm control --reload-rules`)
3. Agrega al usuario actual al grupo `plugdev`

> **⚠️ Importante:** Después de ejecutar el script, debes **cerrar sesión y volver a iniciar sesión** para que los cambios de grupo tomen efecto. Luego, **reconecta los dispositivos USB**.

### Paso 3: Ejecutar la aplicación

```bash
cd ~/Documentos/Electronica/Bode
bash run.sh
```

El script `run.sh` se encarga automáticamente de:

1. ✅ Verificar que Python 3 está instalado
2. ✅ Crear un entorno virtual (`venv/`) si no existe
3. ✅ Instalar/actualizar las dependencias de `requirements.txt`
4. ✅ Ejecutar la aplicación (`python3 -m app.main`)
5. ✅ Desactivar el entorno virtual al cerrar

```
  ╔══════════════════════════════════════╗
  ║         Bode Plot v1.0               ║
  ║   Control de Instrumentos & Bode     ║
  ╚══════════════════════════════════════╝

[OK] Python 3.10.12 detectado
[OK] Entorno virtual activado
[INFO] Iniciando Bode Plot v1.0...
```

---

## Guía de Uso

La aplicación se organiza en **pestañas** que agrupan las funcionalidades por categoría.

### 🔌 Pestaña: Conexión

La primera pestaña permite configurar y establecer la conexión con los instrumentos.

| Acción | Descripción |
|---|---|
| **Seleccionar generador** | Elegir el tipo de generador (FY3200S, Hantek AWG) |
| **Seleccionar osciloscopio** | Elegir el tipo de osciloscopio (Rigol DHO804, Hantek DSO2D15) |
| **Puerto/IP** | Configurar el puerto serial (ej: `/dev/ttyUSB0`) o la dirección IP (ej: `192.168.1.100`) |
| **Detectar** | Buscar instrumentos conectados automáticamente |
| **Conectar** | Establecer la conexión con los instrumentos seleccionados |
| **Desconectar** | Cerrar la conexión de forma segura |

**Flujo típico:**

1. Conectar los instrumentos al PC (USB o LAN)
2. Seleccionar el tipo de generador y osciloscopio en los desplegables
3. Configurar el puerto/IP correspondiente
4. Hacer clic en **Conectar**
5. Verificar que el indicador de estado cambia a ✅ conectado

### 📶 Pestaña: Generador

Control completo del generador de funciones.

| Parámetro | Rango | Descripción |
|---|---|---|
| **Forma de onda** | Senoidal, Triangular, Cuadrada, Pulso | Tipo de señal de salida |
| **Frecuencia** | 0.01 Hz – 24 MHz (FY3200S) | Frecuencia de la señal |
| **Amplitud** | 0 – 20 Vpp (FY3200S) | Amplitud pico a pico |
| **Offset DC** | -10 V – +10 V | Desplazamiento de voltaje DC |
| **Ciclo de trabajo** | 0% – 100% | Solo para onda cuadrada/pulso |
| **Fase** | 0° – 359° | Fase del canal 2 respecto al canal 1 |
| **Salida ON/OFF** | Activar/Desactivar | Control de la salida del canal |

### 📊 Pestaña: Osciloscopio

Configuración y lectura del osciloscopio.

| Parámetro | Descripción |
|---|---|
| **Canal** | Selección de canal de medición (CH1, CH2, CH3, CH4) |
| **Acoplamiento** | DC, AC o GND |
| **Escala vertical** | Volts/división |
| **Escala horizontal** | Tiempo/división |
| **Sonda** | Factor de atenuación de la sonda (1X, 10X, 100X) |
| **Mediciones** | Vpp, Vrms, Frecuencia, Período, Fase |

### 📈 Pestaña: Bode

La pestaña principal para el análisis de respuesta en frecuencia.

| Parámetro | Descripción |
|---|---|
| **Frecuencia inicial** | Frecuencia de inicio del barrido (Hz) |
| **Frecuencia final** | Frecuencia de fin del barrido (Hz) |
| **Número de puntos** | Cantidad de frecuencias a medir |
| **Escala** | Lineal o Logarítmica (recomendado) |
| **Canal de entrada** | Canal del osciloscopio conectado a la entrada del circuito |
| **Canal de salida** | Canal del osciloscopio conectado a la salida del circuito |
| **Amplitud** | Amplitud de la señal del generador |

**Procedimiento de medición:**

1. Conectar el generador a la **entrada** del circuito bajo prueba
2. Conectar un canal del osciloscopio a la **entrada** (referencia)
3. Conectar otro canal del osciloscopio a la **salida** del circuito
4. Configurar los parámetros del barrido (frecuencia inicio/fin, puntos)
5. Hacer clic en **Iniciar Barrido**
6. Esperar a que la aplicación complete las mediciones
7. Los gráficos de Magnitud (dB) y Fase (°) se generan automáticamente
8. Opcionalmente, **exportar** los datos a CSV

**Cálculo de magnitud:**

```
Magnitud (dB) = 20 × log₁₀(Vout / Vin)
```

### 🔊 Pestaña: AWG (Generador de Forma Arbitraria)

Control del generador de forma de onda arbitraria integrado en el Hantek DSO2D15.

| Parámetro | Rango | Descripción |
|---|---|---|
| **Función** | Sine, Square, Ramp, Pulse, Noise, DC, ARB | Tipo de forma de onda |
| **Frecuencia** | 0.1 Hz – 25 MHz | Frecuencia de la señal |
| **Amplitud** | 0 – 6 Vpp | Amplitud pico a pico |
| **Offset** | -3 V – +3 V | Desplazamiento DC |
| **Salida** | ON / OFF | Activar/desactivar la salida |

---

## Instrumentos Soportados

### Generadores de Funciones

| Instrumento | Conexión | Protocolo | Ancho de Banda | Plugin |
|---|---|---|---|---|
| **FeelTech FY3200S** | USB-Serial (CH340) | Serial 9600 8N1 | 24 MHz | `fy3200s` |
| **Hantek DSO2D15 AWG** | USB (USBTMC) | SCPI sobre USBTMC | 25 MHz | `hantek_awg` |

### Osciloscopios

| Instrumento | Conexión | Protocolo | Ancho de Banda | Canales | Plugin |
|---|---|---|---|---|---|
| **Rigol DHO804** | LAN (TCP/IP) | SCPI sobre TCP 5025 | 70 MHz | 4 | `rigol_dho804` |
| **Hantek DSO2D15** | USB (USBTMC) | SCPI sobre USBTMC | 150 MHz | 2 | `hantek_dso2d15` |

---

## Arquitectura de Plugins

La aplicación utiliza un sistema de plugins modular para soportar diferentes instrumentos. Cada instrumento se implementa como un plugin independiente.

### Estructura de Directorios

```
app/
├── plugins/
│   ├── __init__.py
│   ├── generators/
│   │   ├── __init__.py
│   │   ├── fy3200s/           # Plugin del FeelTech FY3200S
│   │   │   └── __init__.py
│   │   └── hantek_awg/        # Plugin del AWG del Hantek
│   │       └── __init__.py
│   └── oscilloscopes/
│       ├── __init__.py
│       ├── rigol_dho804/      # Plugin del Rigol DHO804
│       │   └── __init__.py
│       └── hantek_dso2d15/    # Plugin del Hantek DSO2D15
│           └── __init__.py
```

### Cómo agregar un nuevo instrumento

Consulta la guía completa en: [guia_plugins.md](guia_plugins.md)

**Resumen rápido:**

1. Crear una carpeta nueva en `app/plugins/generators/` o `app/plugins/oscilloscopes/`
2. Implementar la clase del driver heredando de `BaseGenerator` o `BaseOscilloscope`
3. Implementar la función `register()` en el `__init__.py` del plugin
4. El sistema de plugins lo detectará automáticamente

---

## Capturas de Pantalla

> *Las capturas de pantalla se agregarán en futuras versiones de la documentación.*

<!-- TODO: Agregar capturas de pantalla -->

| Pestaña | Descripción | Imagen |
|---|---|---|
| Conexión | Pantalla de configuración y conexión de instrumentos | *pendiente* |
| Generador | Control del generador de funciones | *pendiente* |
| Osciloscopio | Configuración y lecturas del osciloscopio | *pendiente* |
| Bode | Gráfico de diagrama de Bode en tiempo real | *pendiente* |
| AWG | Control del generador de onda arbitraria | *pendiente* |

---

## Solución de Problemas

### Problemas de Conexión USB

#### ❌ Permiso denegado al acceder al dispositivo USB

```
Error: [Errno 13] Permission denied: '/dev/ttyUSB0'
```

**Solución:**

1. Ejecutar el script de configuración udev:
   ```bash
   sudo bash setup_udev.sh
   ```
2. Cerrar sesión y volver a iniciar sesión
3. Reconectar el dispositivo USB
4. Verificar pertenencia al grupo:
   ```bash
   groups $USER | grep plugdev
   ```

#### ❌ Dispositivo USB no detectado

**Verificar conexión física:**
```bash
# Ver dispositivos USB conectados
lsusb

# Buscar el Hantek DSO2D15
lsusb | grep 04b4

# Buscar el FY3200S (chip CH340)
lsusb | grep 1a86
```

**Verificar puerto serial:**
```bash
# Listar puertos seriales disponibles
ls -la /dev/ttyUSB*

# Ver mensajes del kernel sobre USB
dmesg | tail -20
```

### Problemas de Conexión de Red (Rigol DHO804)

#### ❌ No se puede conectar al osciloscopio por red

**Verificar conectividad:**
```bash
# Verificar que el osciloscopio responde en la red
ping 192.168.1.100

# Verificar que el puerto SCPI está abierto
nc -zv 192.168.1.100 5025
```

**Verificar configuración en el osciloscopio:**
- Menú → Utility → IO Setting → LAN Config
- Verificar que la IP esté en la misma subred que el PC
- Verificar que el puerto sea 5025

### Problemas con el Entorno Virtual

#### ❌ Error al crear el entorno virtual

```
Error: No module named 'venv'
```

**Solución:**
```bash
sudo apt install python3-venv
```

#### ❌ Error de dependencias

```bash
# Eliminar y recrear el entorno virtual
rm -rf venv/
bash run.sh   # Se recreará automáticamente
```

### Problemas con PyQt6

#### ❌ Error al importar PyQt6

```
ModuleNotFoundError: No module named 'PyQt6'
```

**Solución:**
```bash
# Dentro del entorno virtual:
source venv/bin/activate
pip install --upgrade PyQt6
```

#### ❌ Error de librerías Qt

```
qt.qpa.plugin: Could not load the Qt platform plugin "xcb"
```

**Solución:**
```bash
sudo apt install libxcb-xinerama0 libxcb-cursor0
```

### Problemas de Comunicación con Instrumentos

#### ❌ El generador FY3200S no responde

- Verificar que el puerto serial es correcto (`/dev/ttyUSB0`, `/dev/ttyUSB1`, etc.)
- Verificar los parámetros: **9600 baud, 8N1**
- Verificar que el cable USB está bien conectado
- Intentar con otro cable USB (el chip CH340 a veces es sensible)

#### ❌ Lecturas incorrectas del osciloscopio

- Verificar que las sondas estén correctamente compensadas
- Verificar el factor de atenuación de la sonda (1X vs 10X)
- Verificar que la escala vertical sea adecuada para la señal

### Registro de Depuración

Para obtener más información sobre errores, ejecutar la aplicación con salida de depuración:

```bash
# Ejecutar con salida detallada
bash run.sh --debug

# O directamente:
source venv/bin/activate
python3 -m app.main --debug
```

---

## Documentación Adicional

| Documento | Descripción |
|---|---|
| [protocolo_fy3200s.md](protocolo_fy3200s.md) | Protocolo serial completo del FeelTech FY3200S |
| [protocolo_rigol_dho804.md](protocolo_rigol_dho804.md) | Protocolo SCPI del Rigol DHO804 |
| [protocolo_hantek_dso2d15.md](protocolo_hantek_dso2d15.md) | Protocolo SCPI del Hantek DSO2D15 |
| [guia_plugins.md](guia_plugins.md) | Guía de desarrollo de plugins para nuevos instrumentos |

---

## Licencia

```
MIT License

Copyright (c) 2024 Bode Plot v1.0

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

*Bode Plot v1.0 — Documentación generada el 2024*
