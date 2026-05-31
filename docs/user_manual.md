# Bode Plot v1.0 — Manual de Usuario

## Introducción
Bode Plot v1.0 es una aplicación de Python construida sobre PyQt6 para automatizar pruebas y controlar instrumentación electrónica mediante protocolos modernos y heredados (LAN, USB, Serial RS-232).

Su función principal es orquestar la comunicación entre Generadores de Funciones y Osciloscopios para inyectar señales en circuitos y graficar dinámicamente su respuesta en frecuencia (Diagrama de Bode).

## Pestañas Principales

### 1. Pestaña de Generadores
Controla generadores conectados.
- Utiliza la tarjeta de conexión para seleccionar el dispositivo (Ej. Feeltech FY3200S o Hantek AWG).
- Ingresa el puerto `/dev/ttyUSB0` (Para serial) o Déjalo en detección automática.
- Pulsa "Conectar". El led verde indicará comunicación estable.
- Ajusta frecuencia usando los SpinBox o la **perilla giratoria rotatoria** en pantalla haciendo clic y arrastrando el mouse.
- Controla el modo de barrido interno del generador (Sweeper).

### 2. Pestaña de Osciloscopios
Control remoto completo para diagnóstico de laboratorio.
- Modifica la base de tiempos, escala vertical y opciones de Trigger sin tocar el dispositivo.
- Permite forzar disparos (Force Trigger) o capturar la señal de una vez (Single).
- Visualiza la forma de onda decodificada en tiempo real gracias a un motor embebido de matplotlib y pyqtgraph.
- Captura pantallas (Screenshots) presionando el botón "Capturar Pantalla".

### 3. Pestaña de Bode Plot
La herramienta principal de automatización.
- **Instrumentos**: Selecciona cuál será tu fuente de señal (Generador) y tu instrumento de medición (Osciloscopio).
- **Parámetros de Barrido**:
  - `Frec. Inicial / Final`: Rango del barrido.
  - `Pts/Década`: Precisión del gráfico logarítmico (más puntos = mayor precisión pero más tardado).
  - `Amplitud`: Fuerza de la señal de estímulo (Vpp).
- **Canales**: Por defecto inyecta la señal por CH1 y la analiza contra CH2.
- **Avanzado**:
  - `Cálculo de Fase`: Permite extraer la fase usando FFT (recomendado) o usando la medición propia del osciloscopio.
  - `Asentamiento`: Deja al osciloscopio estabilizar su base de tiempo y capturar un periodo limpio en bajas frecuencias (Automático).
- **Exportación**: Al terminar, guarda el archivo en formato `.csv` para análisis o exporta la gráfica como `.png`.

## Solución de Problemas (Troubleshooting)

1. **Permisos Denegados en /dev/ttyUSBx**:
   Si el sistema marca "Permiso Denegado", ejecuta el script provisto `setup_udev.sh` con privilegios de root (`sudo`). Esto otorgará permanentemente a tu usuario los derechos de acceso a dispositivos de laboratorio, y luego desconecta y reconecta tu cable.

2. **Osciloscopio Rigol no detectado**:
   Asegúrate de que la IP `192.168.1.84` esté correctamente mapeada y dentro del subrango LAN de tu computadora. Verifica con `ping 192.168.1.84`. Si su IP cambió, ajusta el valor en la pantalla de "Conexión".
