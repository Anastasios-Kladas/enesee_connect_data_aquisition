#!/usr/bin/env python3
"""
Simple MQTT subscriber to view messages on the terminal
"""
import paho.mqtt.client as mqtt
import json
import sys

def on_connect(client, userdata, flags, rc):
    """Callback when connected to broker"""
    if rc == 0:
        print("Connected to MQTT broker")
        client.subscribe("sensors/data")
        print("Subscribed to topic: sensors/data")
        print("Waiting for messages...\n")
    else:
        print(f"Failed to connect, return code {rc}")
        sys.exit(1)

def on_message(client, userdata, msg):
    """Callback when message is received"""
    try:
        data = json.loads(msg.payload.decode())
        print(f"Topic: {msg.topic}")
        print(f"Message: {json.dumps(data, indent=2)}")
        print("-" * 50)
    except json.JSONDecodeError:
        print(f"Topic: {msg.topic}")
        print(f"Message: {msg.payload.decode()}")
        print("-" * 50)

def main():
    # MQTT broker configuration
    broker = "localhost"  # Use localhost since we're running from host
    port = 1883
    topic = "sensors/data"
    
    # Create client
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        print(f"Connecting to MQTT broker at {broker}:{port}...")
        client.connect(broker, port, 60)
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nDisconnecting...")
        client.disconnect()
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

