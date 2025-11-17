# Fix Kafka Import Error in IPython/Jupyter

## Quick Fix

Since you're running code in IPython which uses Python 3.9, you need to install kafka-python in that environment.

### Option 1: Run this in IPython/Jupyter

Open a new cell in your IPython/Jupyter notebook and run:

```python
import sys
import subprocess

# Install kafka-python>=2.0.0 in Python 3.9 user site-packages
subprocess.check_call([
    sys.executable, "-m", "pip", "install", 
    "--user", "--upgrade", "kafka-python>=2.0.0"
])

# Verify installation
from kafka import KafkaProducer
print("✅ kafka-python installed successfully!")
```

### Option 2: Install from Terminal (if IPython is in PATH)

```bash
# Find which Python IPython uses
ipython --version
which ipython

# Install using that Python
python3.9 -m pip install --user --upgrade "kafka-python>=2.0.0"
```

### Option 3: Use pip directly

```bash
pip3.9 install --user --upgrade "kafka-python>=2.0.0"
```

### Option 4: Manual Installation

If the above doesn't work, you can manually install to the site-packages directory:

```bash
# Download and install kafka-python
cd /tmp
pip3 download "kafka-python>=2.0.0"
pip3 install --user --target ~/Library/Python/3.9/lib/python/site-packages kafka-python-*.whl
```

## After Installation

1. **Restart IPython/Jupyter kernel** - This is important!
   - In Jupyter: Kernel → Restart
   - In IPython: Exit and restart

2. **Verify the fix:**
   ```python
   from kafka import KafkaProducer, KafkaConsumer
   print("✅ Success! No more syntax errors.")
   ```

## What Was the Problem?

- You had `kafka-1.3.5` installed (very old version)
- This version used `async` as a variable name
- `async` became a reserved keyword in Python 3.7+
- Python 3.9 couldn't parse the old code → SyntaxError
- Solution: Remove old version, install `kafka-python>=2.0.0`

## Alternative: Use Docker Instead

If you continue having issues, you can run the code in Docker where everything is already set up:

```bash
docker compose up -d
docker compose logs -f enersee-connect
```

The Docker container has kafka-python>=2.0.0 already installed in requirements.txt.

