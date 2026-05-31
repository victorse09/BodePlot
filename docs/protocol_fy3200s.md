# Protocolo de Comunicación: Feeltech FY3200S

El generador de funciones Feeltech FY3200S se comunica vía un chip convertidor CH340 de USB a Serial (UART). Utiliza un protocolo ASCII simple.

## Parámetros del Puerto Serial
- **Baud Rate**: 9600 bps
- **Bits de datos**: 8
- **Bits de parada**: 1
- **Paridad**: Ninguna (None)
- **Terminador**: Salto de línea `\n` (0x0A)

## Formato de Comando

Los comandos están compuestos generalmente por:
`[Prefijo de Canal] + [Comando] + [Valor]`

### Prefijos de Canal
- `b`: Canal principal (CH1)
- `d`: Canal secundario (CH2)
- `a`: Comandos de sistema (p.ej. Identificación)

### Comandos Comunes

#### Identificación del Dispositivo
- **Envía**: `a\n`
- **Respuesta**: El modelo del dispositivo (e.g. `FY3200S`)

#### Ajuste de Frecuencia (`f`)
La frecuencia se envía como un número entero de 9 dígitos en centésimas de Hertz.
- `b` + `f` + `[9 dígitos]`
- Ejemplo: Para 1 kHz (1000 Hz = 100000 centésimas): `bf000100000\n`

#### Ajuste de Amplitud (`a`)
La amplitud se ajusta en Voltios pico a pico (Vpp).
- `b` + `a` + `[Valor en Vpp con un decimal]`
- Ejemplo: Para 5.0 Vpp: `ba5.0\n`

#### Ajuste de Forma de Onda (`w`)
- `b` + `w` + `[Índice]`
- Índices:
  - `0`: Senoidal
  - `1`: Triangular
  - `2`: Cuadrada
  - `3`: Pulso

#### Ajuste de Offset DC (`o`)
- `b` + `o` + `[Valor en V con un decimal]`
- Ejemplo: Para 2.5V de offset: `bo2.5\n`

#### Ajuste de Ciclo de Trabajo (`d`)
- `b` + `d` + `[Porcentaje entero 0-100]`
- Ejemplo: 50%: `bd50\n`

#### Activación de Salida (`g`)
- `b` + `g` + `[0/1]`
- `1` = Encendido, `0` = Apagado

#### Ajuste de Fase (Sólo CH2) (`p`)
- `d` + `p` + `[3 dígitos de grado]`
- Ejemplo: Para 90°: `dp090\n`

## Función de Barrido (Sweep)
- `bb[frec]`: Frecuencia de inicio.
- `be[frec]`: Frecuencia final.
- `bt[seg]`: Tiempo de barrido en segundos (3 dígitos).
- `bm[0/1]`: Modo (0=Lineal, 1=Logarítmico).
- `br[0/1]`: Estado del barrido (1=Iniciar, 0=Detener).
