# Kafka Setup and Troubleshooting

## Fixing the kafka-python Import Error

The error you're seeing is because you have an **old version of kafka-python** installed that's incompatible with Python 3.7+ (it uses `async` as a variable name, which is now a reserved keyword).

## Solution: Upgrade kafka-python

### Option 1: Using pip (if you have a virtual environment)

```bash
# If using a virtual environment
pip install --upgrade "kafka-python>=2.0.0"

# Or if using pipenv (in the enersee-connect directory)
cd enersee-connect
pipenv install "kafka-python>=2.0.0"
```

### Option 2: Using pip with --user flag (for system Python)

```bash
pip3 install --user --upgrade "kafka-python>=2.0.0"
```

### Option 3: Remove old version and reinstall

```bash
# Find where kafka is installed
python3 -c "import kafka; print(kafka.__file__)"

# Remove the old kafka-python
pip3 uninstall kafka-python

# Install the latest version
pip3 install --user "kafka-python>=2.0.0"
```

### Option 4: Using a virtual environment (Recommended)

```bash
# Create a virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install kafka-python
pip install "kafka-python>=2.0.0" pandas paho-mqtt psycopg2-binary
```

## Running the Code

### In Docker (Recommended)

The code will work in Docker without needing to install kafka-python locally:

```bash
# Start all services including Kafka
docker compose up -d

# View logs
docker compose logs -f enersee-connect
```

### Locally (requires kafka-python>=2.0.0)

1. **Start Kafka broker:**
   ```bash
   docker compose up -d zookeeper kafka
   ```

2. **Run the script:**
   ```bash
   # Make sure kafka-python>=2.0.0 is installed
   python3 enersee-connect/DAQ.py
   ```

## Verifying Installation

```bash
# Check kafka-python version
python3 -c "import kafka; print(kafka.__version__)"
# Should show 2.0.0 or higher

# Test import
python3 -c "from kafka import KafkaProducer; print('OK')"
```

## Docker Services

The `docker-compose.yml` now includes:
- **Zookeeper**: Required for Kafka
- **Kafka**: Message broker on port 9092

To start Kafka:
```bash
docker compose up -d zookeeper kafka
```

## Code Changes

The `DAQ.py` file has been updated to:
- ✅ Handle missing/old kafka-python gracefully
- ✅ Detect if running in Docker or locally
- ✅ Use correct Kafka broker address (`kafka:9092` in Docker, `localhost:9092` locally)
- ✅ Continue working even if Kafka is unavailable
- ✅ Provide clear error messages

## Troubleshooting

### Error: "SyntaxError: invalid syntax" with kafka-python

**Cause:** Old version of kafka-python (< 2.0.0) incompatible with Python 3.7+

**Solution:** Upgrade to kafka-python>=2.0.0 (see above)

### Error: "Connection refused" when connecting to Kafka

**Cause:** Kafka broker not running

**Solution:**
```bash
# Start Kafka
docker compose up -d zookeeper kafka

# Wait a few seconds for Kafka to start
sleep 10

# Check if Kafka is running
docker compose ps kafka
```

### Error: "No module named 'kafka'"

**Cause:** kafka-python not installed

**Solution:** Install kafka-python (see above)

### Running in Jupyter/IPython

If you're running in Jupyter/IPython and getting the error:
1. Make sure you've upgraded kafka-python in the same Python environment
2. Restart the Jupyter kernel after installing
3. Or use Docker to run the code instead

## Next Steps

1. Upgrade kafka-python to >=2.0.0
2. Start Kafka: `docker compose up -d zookeeper kafka`
3. Run the code: `python3 enersee-connect/DAQ.py` or use Docker
4. Check logs: `docker compose logs -f enersee-connect`

