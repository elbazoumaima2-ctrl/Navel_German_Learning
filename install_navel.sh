
#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

echo "========================================"
echo "Navel German Learning - Installation"
echo "========================================"

echo "Checking Python..."

python3 --version

echo "Creating virtual environment..."

python3 -m venv --system-site-packages .venv-navel

source .venv-navel/bin/activate

echo "Checking official Navel SDK..."

if ! python -c "import navel"; then
    echo "ERROR: Official Navel SDK is not available."
    echo "Please check the Navel SDK installation."
    exit 1
fi

echo "Installing Python dependencies..."

python -m pip install -r requirements-navel.txt

echo "Checking dependencies..."

python -m pip check

echo "Checking application syntax..."

python -m compileall -q \
    ai games learning robot vision \
    app.py main_navel.py

if [ ! -f .env ]; then
    cp .env.example .env
    echo "Please configure your API key in .env"
fi

echo "========================================"
echo "Installation completed."
echo "========================================"

echo "To start the application:"
echo "source .venv-navel/bin/activate"
echo "python main_navel.py"
