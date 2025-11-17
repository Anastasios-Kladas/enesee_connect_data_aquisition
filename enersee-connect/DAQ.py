#%%
import json
import datetime
import paho.mqtt.client as mqtt
import psycopg2
import time
import os
import logging

# Try to import pandas (optional)
try:
    import pandas as pd
except ImportError:
    pd = None

# Try to import Kafka
try:
    from kafka import KafkaConsumer, KafkaProducer
    KAFKA_AVAILABLE = True
except (ImportError, SyntaxError) as e:
    print(f"Warning: Kafka not available: {e}")
    print("Install kafka-python>=2.0.0: pip install 'kafka-python>=2.0.0'")
    KAFKA_AVAILABLE = False
    KafkaProducer = None

data_label_dict = {'energy_random': 'energy_meter'}

# Set up logger for DAQ processing
daq_logger = logging.getLogger('daq_processing')
daq_logger.setLevel(logging.INFO)
if not daq_logger.hasHandlers():
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    daq_logger.addHandler(handler)

#%%
# Transformation functions

def fix_timestamp(row):
    # Example implementation: Parse string timestamp and format as ISO8601
    import datetime
    if 'time' in row:
        try:
            t = row['time']
            if isinstance(t, str):
                dt = datetime.datetime.fromisoformat(t)
                row['time'] = dt.isoformat()
        except Exception as e:
            daq_logger.warning(f"Failed to fix timestamp: {e}")
    return row




def fix_label(row, data_label_dict = data_label_dict):
    new_row = {}
    for k, v in row.items():
        if k in data_label_dict.keys():
            k = data_label_dict[k]
        new_row[k] = v
    return new_row

#%%
# Kafka configuration
RAW_TOPIC = 'energy_raw'
FIXED_TIMESTAMP_TOPIC = 'energy_fixed_timestamp'
FIXED_LABEL_TOPIC = 'energy_fixed_label'

# Determine Kafka broker address
# In Docker, use service name; locally, use localhost
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'kafka:9092' if os.path.exists('/.dockerenv') else 'localhost:9092')

# Initialize Kafka producer if available
producer = None
if KAFKA_AVAILABLE:
    try:
        producer = KafkaProducer(
            bootstrap_servers=[KAFKA_BROKER],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            request_timeout_ms=3000,
            api_version=(0, 10, 1)
        )
        daq_logger.info(f"Kafka producer initialized, broker: {KAFKA_BROKER}")
    except Exception as e:
        daq_logger.warning(f"Failed to initialize Kafka producer: {e}")
        daq_logger.warning("Continuing without Kafka...")
        producer = None
else:
    daq_logger.warning("Kafka not available, running without Kafka support")

mqtt_data_cache = []

#%%
# PostgreSQL database configuration

def get_db_connection():
    """Get PostgreSQL database connection based on environment"""
    # Determine database connection parameters
    if os.path.exists('/.dockerenv') or os.path.exists('/app'):
        # Running in Docker
        db_host = "db"  # Service name in Docker Compose
    else:
        # Running locally
        db_host = "localhost"
    
    db_config = {
        'host': db_host,
        'port': 5432,
        'database': os.getenv('POSTGRES_DB', 'daq_db'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'password')
    }
    
    try:
        conn = psycopg2.connect(**db_config)
        return conn
    except Exception as e:
        daq_logger.error(f"Failed to connect to PostgreSQL: {e}")
        return None

def init_db_connection():
    """Initialize and test database connection"""
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT version();")
                version = cur.fetchone()
                daq_logger.info(f"Connected to PostgreSQL: {version[0]}")
            conn.close()
            return True
        except Exception as e:
            daq_logger.error(f"Error testing database connection: {e}")
            conn.close()
            return False
    return False

def insert_sensor_data(data, meter_id=None):
    """
    Insert processed sensor data into PostgreSQL sensor_data table
    
    Args:
        data: Dictionary with processed sensor data (e.g., {'time': '...', 'energy_meter': 310})
        meter_id: Optional meter ID, will be extracted from data or default to 1
    """
    conn = get_db_connection()
    if not conn:
        daq_logger.warning("Database connection failed, skipping insert")
        return False
    
    try:
        with conn.cursor() as cur:
            # Extract values from data dictionary
            # Assume the value is in a field like 'energy_meter' or similar
            value = None
            label = None
            
            # Find the numeric value (energy_meter or similar)
            for key, val in data.items():
                if key != 'time' and isinstance(val, (int, float)):
                    value = float(val)
                    label = key  # Use the key as the label
                    break
            
            # Extract or default meter_id
            if meter_id is None:
                meter_id = data.get('meter_id', 1)
            
            # Extract timestamp
            timestamp_str = data.get('time')
            if timestamp_str:
                try:
                    # Try to parse ISO format timestamp
                    if isinstance(timestamp_str, str):
                        timestamp = datetime.datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                    else:
                        timestamp = timestamp_str
                except Exception as e:
                    daq_logger.warning(f"Failed to parse timestamp {timestamp_str}: {e}")
                    timestamp = datetime.datetime.now()
            else:
                timestamp = datetime.datetime.now()
            
            # Insert into database
            insert_query = """
                INSERT INTO sensor_data (meter_id, value, label, timestamp)
                VALUES (%s, %s, %s, %s)
            """
            cur.execute(insert_query, (meter_id, value, label, timestamp))
            conn.commit()
            
            daq_logger.info(f"Inserted data: meter_id={meter_id}, value={value}, label={label}, timestamp={timestamp}")
            return True
            
    except Exception as e:
        daq_logger.error(f"Error inserting data into database: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

# Test database connection on startup
if not init_db_connection():
    daq_logger.warning("Database connection failed, continuing without database inserts")

#%%
# MQTT callback functions

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.subscribe("sensors/data")
    else:
        print(f"Failed to connect to MQTT Broker, return code {rc}")

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)
        # Push raw data to cache for further processing
        mqtt_data_cache.append(data)
        # Publish to Kafka raw topic if available
        if producer is not None:
            try:
                producer.send(RAW_TOPIC, data)
            except Exception as kafka_error:
                daq_logger.warning(f"Failed to send to Kafka: {kafka_error}")
    except Exception as e:
        daq_logger.error(f"Error in on_message: {e}")

# Set up MQTT client
mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

# Determine MQTT broker address based on environment
# In Docker, use service name; locally, use localhost
if os.path.exists('/.dockerenv') or os.path.exists('/app'):
    # Running in Docker
    MQTT_BROKER = "mqtt-broker"  # Service name in Docker Compose
else:
    # Running locally
    MQTT_BROKER = "localhost"  # Use localhost when running outside Docker

MQTT_PORT = 1883

mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()
daq_logger.info(f"Connected to MQTT broker: {MQTT_BROKER}:{MQTT_PORT}")

# Main processing loop without threading
daq_logger.info("Starting DAQ processing loop...")
try:
    while True:
        if mqtt_data_cache:
            # Pop data from cache (FIFO)
            data = mqtt_data_cache.pop(0)
            # Fix timestamp
            fixed_time_data = fix_timestamp(data.copy())
            # Publish to Kafka "fixed_timestamp" topic if available
            if producer is not None:
                try:
                    producer.send(FIXED_TIMESTAMP_TOPIC, fixed_time_data)
                except Exception as e:
                    daq_logger.warning(f"Failed to send to Kafka topic {FIXED_TIMESTAMP_TOPIC}: {e}")
            
            # Fix label
            fixed_label_data = fix_label(fixed_time_data)
            # Publish to Kafka "fixed_label" topic if available
            if producer is not None:
                try:
                    producer.send(FIXED_LABEL_TOPIC, fixed_label_data)
                except Exception as e:
                    daq_logger.warning(f"Failed to send to Kafka topic {FIXED_LABEL_TOPIC}: {e}")
            
            # Insert into PostgreSQL database
            insert_sensor_data(fixed_label_data)
            
            # Log the final fixed result
            daq_logger.info(f"Processed data: {json.dumps(fixed_label_data)}")
        else:
            time.sleep(1)


       
except KeyboardInterrupt:
    daq_logger.info("Stopping DAQ processing...")
    mqtt_client.loop_stop()
    mqtt_client.disconnect()
    if producer is not None:
        producer.close()





#%%






# %%
