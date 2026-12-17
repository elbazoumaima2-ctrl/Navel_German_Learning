#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

echo "========================================"
echo "Navel German Learning - Installation"
echo "========================================"

# ----------------------------------------
# 1. Check operating system
# ----------------------------------------

echo "Checking operating system..."

if [ "$(uname -s)" != "Linux" ]; then

    echo "ERROR: This installation requires Linux."
    exit 1

fi

if [ -f /etc/os-release ]; then
    cat /etc/os-release
fi

echo "Processor architecture:"
uname -m

# ----------------------------------------
# 2. Check Python
# ----------------------------------------

echo "Checking Python..."

if ! command -v python3 >/dev/null 2>&1; then

    echo "ERROR: Python 3 is not installed."
    exit 1

fi

python3 --version

# ----------------------------------------
# 3. Check Linux system dependencies
# ----------------------------------------

echo "Checking Linux system dependencies..."

if command -v dpkg-query >/dev/null 2>&1; then

    packages=(
        python3-venv
        python3-dev
        portaudio19-dev
        build-essential
        libgl1
        git
    )

    for package in "${packages[@]}"; do

        if dpkg-query -W \
            -f='${Status}' "$package" 2>/dev/null \
            | grep -q "install ok installed"; then

            echo "[OK] $package"

        else

            echo "[WARNING] $package not detected."

        fi

    done

fi

# ----------------------------------------
# 4. Create virtual environment
# ----------------------------------------

echo "Preparing virtual environment..."

if [ ! -f .venv-navel/bin/activate ]; then

    python3 -m venv \
        --system-site-packages \
        .venv-navel

else

    echo "Existing virtual environment found."

fi

source .venv-navel/bin/activate

# ----------------------------------------
# 5. Check official Navel SDK
# ----------------------------------------

echo "Checking official Navel SDK..."

if ! python -c "import navel"; then

    echo "ERROR: Official Navel SDK is unavailable."
    echo "Check the SDK installation and Python environment."
    exit 1

fi

echo "Navel SDK available."

# ----------------------------------------
# 6. Install Python dependencies
# ----------------------------------------

echo "Installing Python dependencies..."

python -m pip install -r requirements_navel.txt

# ----------------------------------------
# 7. Check dependencies
# ----------------------------------------

echo "Checking dependency compatibility..."

python -m pip check

# ----------------------------------------
# 8. Test Python imports
# ----------------------------------------

echo "Testing Python libraries..."

python - <<'PYTHON'

import navel
import openai
import dotenv
import speech_recognition
import pyaudio
import cv2
import ultralytics
import PIL
import numpy

from navel import Robot, HeadCamera

from robot.physical_robot import PhysicalRobot
from robot.camera import NavelCamera
from app import robot_loop

print("All required imports successful.")

PYTHON

# ----------------------------------------
# 9. Check application syntax
# ----------------------------------------

echo "Checking application syntax..."

python -m compileall -q \
    ai \
    games \
    learning \
    robot \
    vision \
    app.py \
    main_navel.py

# ----------------------------------------
# 10. Prepare environment variables
# ----------------------------------------

if [ ! -f .env ]; then

    if [ -f .env.example ]; then

        cp .env.example .env

        echo "Please configure your API key in .env"

    else

        echo "WARNING: .env.example is missing."

    fi

fi

# ----------------------------------------
# Installation completed
# ----------------------------------------

echo "========================================"
echo "Installation completed."
echo "========================================"

echo "Before starting, configure your GROQ_API_KEY."
echo ""
echo "To start the application:"
echo "source .venv-navel/bin/activate"
echo "python main_navel.py"