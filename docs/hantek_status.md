# Estado del Driver Hantek DSO2D15

Este documento resume el estado actual del desarrollo del driver de comunicación SCPI para el equipo Hantek DSO2D15, el cual incorpora tanto un osciloscopio de 2 canales (150MHz) como un generador de funciones AWG integrado (1 canal, 25MHz) en un único dispositivo accesible mediante la interfaz USBTMC.

## Lo que FUNCIONA actualmente

*   **Identificación (IDN)**: El equipo responde correctamente a `*IDN?` reportando su modelo, número de serie y versión de firmware (ej. `3.0.0(240326.00)`).
*   **Ajustes de Interfaz**: Se ha configurado PyVISA exitosamente (usando el backend `@py`) con el formato en crudo sin caracteres de terminación problemáticos al leer binarios (`read_termination = None`).
*   **Lectura de Parámetros**: La escala vertical, el offset y la escala de tiempo (timebase) pueden leerse correctamente en la inicialización.
*   **Comandos de Generador AWG (Escritura)**: El equipo acepta comandos de escritura para configurar el AWG, mediante la sintaxis `:WGEN:FUNC`, `:WGEN:FREQ`, `:WGEN:VOLT` y `:WGEN:OUTP ON`. También responde a `:SOURce:` si no se requieren consultas.
*   **Descarga de Onda (con Workaround)**: Para descargar una onda, se ha logrado evadir el colapso USB deteniendo la adquisición primero (`:STOP`), solicitando todos los datos (`:WAVeform:DATA:ALL?`), capturando el arreglo binario (con su cabecera IEEE 488.2), y finalmente reanudando la captura (`:RUN`).

## Lo que AÚN NO FUNCIONA (o es problemático)

*   **Comandos de Consulta al AWG (Queries)**: Comandos como `:SOURce:FUNCtion?` o `:WGEN:FREQ?` provocan un error de `Timeout (VI_ERROR_TMO)`. El firmware del Hantek simplemente no envía ninguna respuesta a las consultas sobre el estado de su generador, lo que impide sincronizar la interfaz gráfica leyendo los valores directamente de la máquina. Todo el control del generador se realiza de forma ciega (escribir y confiar).
*   **Comando SCPI `:WAVeform:DATA?` (Firmware 3.0.0)**: En la versión 3.0.0 del firmware, el comando documentado `:WAVeform:DATA?` falla rotundamente y se cuelga causando un `VI_ERROR_TMO` de 5 segundos, paralizando todo el bus USBTMC. 
*   **Lectura en Caliente (`:RUN`)**: Si el osciloscopio está activamente midiendo (`:RUN`), cualquier intento de lectura profunda corrompe los buffers y bloquea el equipo. Siempre es necesario detener la captura por completo (`:STOP`) para descargar la memoria de ondas, lo cual interrumpe la visualización en la pantalla física del osciloscopio durante una fracción de segundo.
*   **Desincronización de Buffers**: Si se detiene y se reanuda la lectura para cada canal por separado (ej. CH1, luego CH2), el CH2 puede devolver memorias incompletas (ej. 117 bytes en vez de 4000). La mitigación implementada lee **ambos** canales durante el mismo estado de `:STOP`.

## Notas de Desarrollo

Debido a que el Generador y el Osciloscopio comparten físicamente la misma interfaz y procesador USB interno en el Hantek, todo acceso a PyVISA debe estar encapsulado por un `threading.Lock()` para garantizar que el actualizador de pantalla de la interfaz (Timer) no choque contra las secuencias de envío de frecuencias del Diagrama de Bode.

Cualquier cambio futuro en los drivers del Hantek debe testearse cuidadosamente para asegurar que no se reintroduzcan bloqueos (Timeouts) en el bus de comunicaciones.
