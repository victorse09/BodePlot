"""
Lógica de auto-rango para osciloscopio.

Calcula la escala vertical y base de tiempo óptimas para visualizar
una señal de frecuencia y amplitud conocidas, ajustándose a la
secuencia estándar 1-2-5 de los osciloscopios.
"""

from __future__ import annotations

import math

# Secuencia 1-2-5 extendida de valores estándar de osciloscopio
# Desde 500 µV/div hasta 100 V/div y desde 1 ns/div hasta 50 s/div
_VOLTAGE_SCALES = [
    0.0005, 0.001, 0.002, 0.005,
    0.01, 0.02, 0.05,
    0.1, 0.2, 0.5,
    1.0, 2.0, 5.0,
    10.0, 20.0, 50.0,
    100.0,
]

_TIME_SCALES = [
    1e-9, 2e-9, 5e-9,
    1e-8, 2e-8, 5e-8,
    1e-7, 2e-7, 5e-7,
    1e-6, 2e-6, 5e-6,
    1e-5, 2e-5, 5e-5,
    1e-4, 2e-4, 5e-4,
    1e-3, 2e-3, 5e-3,
    1e-2, 2e-2, 5e-2,
    0.1, 0.2, 0.5,
    1.0, 2.0, 5.0,
    10.0, 20.0, 50.0,
]


def snap_to_standard_scale(
    value: float, scales: list[float] | None = None
) -> float:
    """Devuelve el valor más cercano (hacia arriba) en la secuencia 1-2-5.

    Args:
        value: Valor a ajustar (positivo).
        scales: Lista de escalas permitidas.  Por defecto se usan las
                escalas de voltaje estándar.

    Returns:
        Valor estándar más cercano ≥ *value*.
    """
    if value <= 0:
        return (scales or _VOLTAGE_SCALES)[0]

    if scales is None:
        scales = _VOLTAGE_SCALES

    for s in scales:
        if s >= value * 0.999:   # tolerancia para float
            return s

    # Si el valor excede el rango, devolver el máximo
    return scales[-1]


def calculate_voltage_scale(
    vpp: float, num_divs: int = 8, margin: float = 1.2
) -> float:
    """Calcula la escala V/div óptima para visualizar la señal.

    La señal pico-a-pico debe ocupar al menos el 60 % de la pantalla
    pero no recortarse.

    Args:
        vpp: Amplitud pico-a-pico medida (V).
        num_divs: Número de divisiones verticales de la pantalla.
        margin: Factor de margen (>1) para evitar recorte.

    Returns:
        Escala V/div de la secuencia 1-2-5 estándar.
    """
    if vpp <= 0:
        return _VOLTAGE_SCALES[0]

    ideal = (vpp * margin) / num_divs
    return snap_to_standard_scale(ideal, _VOLTAGE_SCALES)


def calculate_timebase(
    frequency: float, num_cycles: int = 3, num_divs: int = 12
) -> float:
    """Calcula la base de tiempo óptima (s/div) para visualizar la señal.

    Muestra *num_cycles* ciclos completos distribuidos en *num_divs*
    divisiones horizontales.

    Args:
        frequency: Frecuencia de la señal en Hz.
        num_cycles: Número de ciclos a mostrar.
        num_divs: Número de divisiones horizontales de la pantalla.

    Returns:
        Base de tiempo s/div de la secuencia estándar.
    """
    if frequency <= 0:
        return _TIME_SCALES[-1]

    period = 1.0 / frequency
    total_time = period * num_cycles
    ideal = total_time / num_divs
    return snap_to_standard_scale(ideal, _TIME_SCALES)


def detect_clipping(
    measured_vpp: float,
    scale: float,
    num_divs: int = 8,
    threshold: float = 0.95,
) -> bool:
    """Detecta si la señal está recortada (saturando la pantalla).

    Args:
        measured_vpp: Amplitud pico-a-pico medida (V).
        scale: Escala vertical actual (V/div).
        num_divs: Número de divisiones verticales.
        threshold: Fracción de la pantalla a partir de la cual se
                   considera recorte.

    Returns:
        ``True`` si la señal parece estar recortada.
    """
    full_range = scale * num_divs
    if full_range <= 0:
        return True
    ratio = measured_vpp / full_range
    return ratio >= threshold


def auto_range_sequence(
    oscilloscope,
    channel: int,
    frequency: float,
    initial_vpp: float | None = None,
    max_iterations: int = 5,
) -> tuple[float, float]:
    """Ejecuta una secuencia completa de auto-rango sobre un osciloscopio.

    Ajusta iterativamente la escala vertical y la base de tiempo hasta
    que la señal esté correctamente encuadrada.

    Args:
        oscilloscope: Instancia de :class:`BaseOscilloscope`.
        channel: Canal a ajustar.
        frequency: Frecuencia de la señal actual (Hz).
        initial_vpp: VPP estimado (si se conoce).  Si es ``None`` se
                     realiza una medición previa.
        max_iterations: Número máximo de iteraciones de ajuste.

    Returns:
        Tupla ``(volts_per_div, sec_per_div)`` aplicados.
    """
    # Base de tiempo basada en frecuencia (independiente de amplitud)
    sec_per_div = calculate_timebase(frequency)
    oscilloscope.set_timebase(sec_per_div)

    # Primera estimación de escala vertical
    if initial_vpp is not None and initial_vpp > 0:
        v_scale = calculate_voltage_scale(initial_vpp)
    else:
        v_scale = _VOLTAGE_SCALES[-1]  # empezar con escala máxima

    oscilloscope.set_channel_scale(channel, v_scale)

    for _ in range(max_iterations):
        import time
        time.sleep(max(0.05, 2.0 / max(frequency, 1.0)))

        try:
            vpp = oscilloscope.measure(channel, "VPP")
        except Exception:
            break

        if vpp <= 0:
            break

        if detect_clipping(vpp, v_scale):
            # Señal recortada → aumentar escala
            idx = _VOLTAGE_SCALES.index(v_scale) if v_scale in _VOLTAGE_SCALES else -1
            if idx < len(_VOLTAGE_SCALES) - 1:
                v_scale = _VOLTAGE_SCALES[idx + 1]
            else:
                break
        else:
            new_scale = calculate_voltage_scale(vpp)
            if new_scale == v_scale:
                break
            v_scale = new_scale

        oscilloscope.set_channel_scale(channel, v_scale)

    return v_scale, sec_per_div
