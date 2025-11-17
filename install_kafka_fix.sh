#!/bin/bash
# Script to install kafka-python>=2.0.0 in Python 3.9 user site-packages

echo "Installing kafka-python>=2.0.0 for Python 3.9..."

# Find Python 3.9
PYTHON39=$(which python3.9 2>/dev/null || find /usr/local/bin /opt/homebrew/bin ~/.pyenv/versions -name "python3.9" 2>/dev/null | head -1)

if [ -z "$PYTHON39" ]; then
    echo "Python 3.9 not found in PATH. Trying to use IPython's Python..."
    # Try to find Python used by IPython
    if command -v ipython &> /dev/null; then
        PYTHON39=$(ipython --version 2>&1 | head -1)
        echo "Found IPython, but need Python executable..."
    fi
    
    # Alternative: install in the user site-packages directly using pip
    echo "Attempting to install using pip in Python 3.9 user site-packages..."
    python3 -m pip install --user --target ~/Library/Python/3.9/lib/python/site-packages "kafka-python>=2.0.0" 2>&1 | tail -5
    
    if [ $? -eq 0 ]; then
        echo "✅ Installed successfully!"
    else
        echo ""
        echo "Please run this in IPython/Jupyter:"
        echo "  import sys"
        echo "  !{sys.executable} -m pip install --user 'kafka-python>=2.0.0'"
    fi
else
    echo "Found Python 3.9 at: $PYTHON39"
    $PYTHON39 -m pip install --user --upgrade "kafka-python>=2.0.0"
fi

echo ""
echo "Verification:"
python3 -c "import sys; print(f'Python: {sys.version}'); from kafka import KafkaProducer; print('✅ kafka-python import successful')" 2>&1 || echo "⚠️  Still need to install in Python 3.9"

