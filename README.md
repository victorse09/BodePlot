# BodePlot v1.0

![Bode Plot](screenshot.png)

BodePlot es una aplicación de escritorio desarrollada en Python (PyQt6) diseñada para automatizar la medición de la respuesta en frecuencia (Diagramas de Bode) de circuitos electrónicos.

La aplicación coordina un generador de funciones y un osciloscopio para realizar un barrido de frecuencias, medir la amplitud y la fase de las señales de entrada y salida, y trazar los gráficos de Magnitud (dB) y Fase (grados) en tiempo real.

## Equipos Soportados

Actualmente, el proyecto está diseñado con una arquitectura de plugins que facilita añadir nuevos equipos. El estado actual de los drivers es:

✅ **Operativo (Estable):**
*   **Generador:** Feeltech FY3200S (20MHz) a través de CH340 USB-Serial.
*   **Osciloscopio:** Rigol DHO804 (70MHz) a través de SCPI por LAN (TCP/IP).

⚠️ **En Desarrollo (Experimental):**
*   **Hantek DSO2D15 (150MHz):** Este equipo incluye osciloscopio y generador AWG integrados que se comunican sobre el mismo bus USBTMC. Debido a particularidades en su firmware (v3.0.0), la comunicación SCPI es inestable en lecturas de ondas, pero se está trabajando activamente en un parche. (Ver detalles en [docs/hantek_status.md](docs/hantek_status.md)).

## Características

*   **Barrido Automatizado**: Configura frecuencia inicial, final, puntos por década y amplitud.
*   **Auto-rango Inteligente**: Ajusta automáticamente la base de tiempo del osciloscopio para garantizar una captura óptima (aprox. 3 ciclos visibles en pantalla).
*   **Cálculo Preciso de Fase**: Utiliza procesamiento matemático local (FFT o Correlación Cruzada) sobre los datos crudos, en lugar de mediciones lentas e inexactas de SCPI.
*   **Tema Oscuro y Diseño Moderno**: Una interfaz construida con PyQt6 que luce increíble.
*   **Exportación**: Exporta resultados a CSV o guarda el gráfico como imagen PNG.

## Requisitos y Uso

El proyecto requiere Python 3.10+ y depende principalmente de `PyQt6`, `PyVISA`, `PyVISA-py`, `numpy` y `pyqtgraph`.

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar la aplicación
./run.sh
# o
python -m app.main
```

Para equipos USB en Linux, asegúrate de haber ejecutado el script `setup_udev.sh` para obtener permisos sin necesidad de `sudo`.
