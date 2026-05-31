"""
Exportación de datos de medición Bode.

Soporta CSV, PNG y PDF.
"""

from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Sequence

import numpy as np

logger = logging.getLogger(__name__)


def export_csv(
    filepath: str | Path,
    frequencies: Sequence[float],
    gains: Sequence[float],
    phases: Sequence[float],
    *,
    delimiter: str = ",",
    include_header: bool = True,
) -> None:
    """Exporta los datos de Bode a un archivo CSV.

    Cada fila contiene ``(Frequency_Hz, Gain_dB, Phase_deg)``.

    Args:
        filepath: Ruta del archivo de salida.
        frequencies: Frecuencias en Hz.
        gains: Ganancia en dB.
        phases: Fase en grados.
        delimiter: Separador de columnas.
        include_header: Si ``True`` escribe una fila de encabezado.
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=delimiter)
        if include_header:
            writer.writerow(["Frequency_Hz", "Gain_dB", "Phase_deg"])
        for freq, gain, phase in zip(frequencies, gains, phases):
            writer.writerow([f"{freq:.6f}", f"{gain:.4f}", f"{phase:.2f}"])

    logger.info("Datos exportados a CSV: %s (%d puntos)", filepath, len(frequencies))


def export_png(
    filepath: str | Path,
    figure,
    *,
    dpi: int = 150,
) -> None:
    """Exporta una figura de matplotlib a PNG.

    Args:
        filepath: Ruta del archivo de salida.
        figure: Instancia de ``matplotlib.figure.Figure``.
        dpi: Resolución en puntos por pulgada.
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    figure.savefig(
        str(filepath),
        format="png",
        dpi=dpi,
        bbox_inches="tight",
        facecolor=figure.get_facecolor(),
        edgecolor="none",
    )
    logger.info("Figura exportada a PNG: %s (%d dpi)", filepath, dpi)


def export_pdf(
    filepath: str | Path,
    figure,
    *,
    dpi: int = 300,
) -> None:
    """Exporta una figura de matplotlib a PDF.

    Args:
        filepath: Ruta del archivo de salida.
        figure: Instancia de ``matplotlib.figure.Figure``.
        dpi: Resolución en puntos por pulgada.
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    figure.savefig(
        str(filepath),
        format="pdf",
        dpi=dpi,
        bbox_inches="tight",
    )
    logger.info("Figura exportada a PDF: %s", filepath)
