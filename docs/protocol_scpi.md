# Protocolos de Comunicación SCPI

La aplicación Bode Plot v1.0 implementa comunicación SCPI (Standard Commands for Programmable Instruments) tanto para dispositivos LAN (Rigol DHO804) como USBTMC (Hantek DSO2D15).

## Rigol DHO804 (LAN LXI)
Se comunica utilizando Sockets TCP puros en el puerto por defecto `5025`.

### Comandos Destacados
- **Identificación**: `*IDN?`
- **Control de Ejecución**: `:RUN`, `:STOP`, `:SINGle`, `:TFORce`
- **Canales**:
  - Encendido: `:CHANnel1:DISPlay ON`
  - Escala: `:CHANnel1:SCALe 0.5` (500mV/div)
  - Acoplamiento: `:CHANnel1:COUPling DC`
- **Base de Tiempo**: `:TIMebase:MAIN:SCALe 0.001` (1ms/div)
- **Trigger**:
  - Fuente: `:TRIGger:EDGe:SOURce CHANnel1`
  - Nivel: `:TRIGger:EDGe:LEVel 1.5` (1.5V)
- **Mediciones Automáticas**: `:MEASure:ITEM VPP,CHANnel1` (devuelve el valor del voltaje pico a pico)
- **Obtención de Formas de Onda**:
  - Se cambia el formato a binario y 16-bits: `:WAVeform:FORMat WORD`
  - La data se extrae con la cabecera TMC tipo `#900001000...` seguido por la data en crudo.
- **Captura de Pantalla**: `:DISPlay:DATA?` (Devuelve archivo en formato PNG/BMP)

## Hantek DSO2D15 (USBTMC)
El osciloscopio Hantek utiliza el protocolo USBTMC (USB Test and Measurement Class), facilitado por PyVISA (`@py`).

### Comandos Especiales Hantek
- **Manejo de Ondas**: Al igual que Rigol, la onda se obtiene usando cabeceras TMC. Sin embargo, en el Hantek la conversión de los valores analógicos a voltios requiere solicitar explícitamente el rango actual y el offset actual mediante comandos paralelos, dado que la data analógica no viene pre-multiplicada por los coeficientes.
- **AWG Integrado**: 
  - La serie DSO2D15 tiene generador AWG.
  - Comandos: `:SOURce:FREQuency 1000`, `:SOURce:VOLTage 2.0`, `:SOURce:FUNCtion SINusoid`, `:OUTPut ON`
  - Es importante notar que el generador AWG y el osciloscopio comparten el mismo recurso VISA y la misma sesión USBTMC. El driver delega las llamadas del generador al hilo principal del recurso VISA del osciloscopio si el equipo fue detectado.
