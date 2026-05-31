#!/bin/bash
# ============================================================
# Bode Plot v1.0 — Configuración de reglas udev
# ============================================================
# Este script crea las reglas udev necesarias para acceder
# a los instrumentos USB sin necesidad de permisos root.
#
# Ejecutar una sola vez con: sudo bash setup_udev.sh
# ============================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Verificar root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}[ERROR] Este script debe ejecutarse como root:${NC}"
    echo "  sudo bash setup_udev.sh"
    exit 1
fi

RULES_FILE="/etc/udev/rules.d/99-bodeplot-instruments.rules"

echo -e "${YELLOW}[INFO]${NC} Creando reglas udev en $RULES_FILE ..."

cat > "$RULES_FILE" << 'EOF'
# ============================================================
# Bode Plot v1.0 — Reglas udev para instrumentos USB
# ============================================================

# Hantek DSO2D15 — Osciloscopio USB (USBTMC)
SUBSYSTEM=="usb", ATTR{idVendor}=="04b4", ATTR{idProduct}=="fd10", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Hantek DSO2D15 (Compaq profile) — Osciloscopio USB (USBTMC)
SUBSYSTEM=="usb", ATTR{idVendor}=="049f", ATTR{idProduct}=="505e", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Hantek DSO2D15 — Interfaz USBTMC
SUBSYSTEM=="usb", ATTR{idVendor}=="04b5", ATTR{idProduct}=="fd10", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# FeelTech FY3200S — Generador de Funciones (CH340 USB-Serial)
SUBSYSTEM=="usb", ATTR{idVendor}=="1a86", ATTR{idProduct}=="7523", MODE="0666", GROUP="plugdev", TAG+="uaccess"

# Regla genérica para USBTMC (cualquier instrumento USBTMC)
SUBSYSTEM=="usb", ATTR{bInterfaceClass}=="fe", ATTR{bInterfaceSubClass}=="03", MODE="0666", GROUP="plugdev", TAG+="uaccess"
EOF

# Recargar reglas
udevadm control --reload-rules
udevadm trigger

# Agregar usuario actual al grupo plugdev si no está
ACTUAL_USER="${SUDO_USER:-$USER}"
if ! groups "$ACTUAL_USER" | grep -q "plugdev"; then
    usermod -aG plugdev "$ACTUAL_USER"
    echo -e "${YELLOW}[INFO]${NC} Usuario '$ACTUAL_USER' agregado al grupo 'plugdev'"
    echo -e "${YELLOW}[INFO]${NC} Necesitas cerrar sesión y volver a iniciarla para que tome efecto"
fi

echo -e "${GREEN}[OK]${NC} Reglas udev instaladas correctamente"
echo -e "${GREEN}[OK]${NC} Reconecta los dispositivos USB para aplicar los cambios"
