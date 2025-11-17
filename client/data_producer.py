#%%
from datetime import date
import datetime
import json
import time
import paho.mqtt.client as mqtt
import logging
import random
import os

# Configure logging
log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
log_level = logging.INFO

# Determine log directory based on environment
# In Docker, use /app/logs; locally, use ./logs or client/logs
if os.path.exists('/.dockerenv') or os.path.exists('/app'):
    # Running in Docker
    log_dir = '/app/logs'
    broker = "mqtt-broker"  # Service name in Docker Compose
else:
    # Running locally
    # Try to get script directory, fallback to current working directory
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        # __file__ not available in IPython/Jupyter, use current directory
        script_dir = os.getcwd()
        # If we're in the project root, use client/logs
        if os.path.basename(script_dir) != 'client':
            script_dir = os.path.join(script_dir, 'client')
    
    log_dir = os.path.join(script_dir, 'logs')
    broker = "localhost"  # Use localhost when running outside Docker
    
os.makedirs(log_dir, exist_ok=True)

# Configure root logger
logging.basicConfig(
    level=log_level,
    format=log_format,
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'data_producer.log')),
        logging.StreamHandler()  # Also log to console (docker logs)
    ]
)

logger = logging.getLogger(__name__)

def get_dummy_data(init_label = 'energy_random'):
    return {
        'time': str(datetime.datetime.now()),
        init_label: random.randrange(300, 350)
    }


if __name__ == '__main__':
    # MQTT setup
    # broker is set above based on environment (Docker vs local)
    port = 1883
    topic = "sensors/data"

    client = mqtt.Client()
    client.connect(broker, port, 60)
    client.loop_start()

    logger.info("Producer started. Publishing dummy data every 5 seconds...")

    try:
        while True:

            data = get_dummy_data()
            client.publish(topic, json.dumps(data))
            logger.info(f"Published: {data}")
            time.sleep(5)
    except KeyboardInterrupt:
        logger.info("Producer stopped.")
    finally:
        client.loop_stop()
        client.disconnect()



# %%


# %%
