#!/bin/bash
# ============================================================
# Bode Plot v1.0 — Script de Arranque
# ============================================================
# Este script:
#   1. Verifica que Python 3 esté instalado
#   2. Crea un entorno virtual si no existe
#   3. Instala las dependencias necesarias
#   4. Ejecuta la aplicación
#   5. Desactiva el entorno virtual al cerrar
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"
REQ_FILE="$SCRIPT_DIR/requirements.txt"
APP_MODULE="app.main"

# Colores para mensajes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}"
echo "  ╔══════════════════════════════════════╗"
echo "  ║         Bode Plot v1.0               ║"
echo "  ║   Control de Instrumentos & Bode     ║"
echo "  ╚══════════════════════════════════════╝"
echo -e "${NC}"

# --- Verificar Python 3 ---
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR] Python 3 no encontrado. Instálalo con:${NC}"
    echo "  sudo apt install python3 python3-venv python3-pip"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1)
echo -e "${GREEN}[OK]${NC} $PYTHON_VERSION detectado"

# --- Crear entorno virtual si no existe ---
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}[INFO]${NC} Creando entorno virtual en $VENV_DIR ..."
    python3 -m venv "$VENV_DIR"
    echo -e "${GREEN}[OK]${NC} Entorno virtual creado"

    # Activar e instalar dependencias
    source "$VENV_DIR/bin/activate"
    echo -e "${YELLOW}[INFO]${NC} Instalando dependencias..."
    pip install --upgrade pip > /dev/null 2>&1
    pip install -r "$REQ_FILE"
    echo -e "${GREEN}[OK]${NC} Dependencias instaladas"
else
    source "$VENV_DIR/bin/activate"
    echo -e "${GREEN}[OK]${NC} Entorno virtual activado"

    # Verificar si hay dependencias nuevas
    if [ "$REQ_FILE" -nt "$VENV_DIR/.last_install" ] 2>/dev/null; then
        echo -e "${YELLOW}[INFO]${NC} Actualizando dependencias..."
        pip install -r "$REQ_FILE" --quiet
        touch "$VENV_DIR/.last_install"
        echo -e "${GREEN}[OK]${NC} Dependencias actualizadas"
    fi
fi

# Marcar última instalación
touch "$VENV_DIR/.last_install"

# --- Ejecutar la aplicación ---
echo -e "${CYAN}[INFO]${NC} Iniciando Bode Plot v1.0..."
echo ""

cd "$SCRIPT_DIR"
python3 -m "$APP_MODULE" "$@"
EXIT_CODE=$?

# --- Desactivar entorno virtual ---
deactivate 2>/dev/null || true

if [ $EXIT_CODE -eq 0 ]; then
    echo -e "\n${GREEN}[OK]${NC} Bode Plot v1.0 cerrado correctamente"
else
    echo -e "\n${YELLOW}[WARN]${NC} Bode Plot v1.0 cerrado con código: $EXIT_CODE"
fi

exit $EXIT_CODE
