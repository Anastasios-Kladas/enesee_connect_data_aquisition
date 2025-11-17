# How to View MQTT Data in Terminal

## Quick Start (Recommended)

### Using Docker (Easiest - No installation needed)

```bash
docker compose exec mqtt-broker mosquitto_sub -h localhost -t "sensors/data" -v
```

This will:
- Connect to the MQTT broker running in Docker
- Subscribe to the `sensors/data` topic
- Display all messages in real-time with verbose output (shows topic name)
- Press `Ctrl+C` to stop

### Using Python Script

1. Install paho-mqtt (if not already installed):
   ```bash
   pip install paho-mqtt
   ```

2. Run the subscriber script:
   ```bash
   python3 mqtt_subscribe.py
   ```

## MQTT Topic Information

- **Topic:** `sensors/data`
- **Broker:** `localhost:1883` (from host machine) or `mqtt-broker:1883` (from Docker containers)
- **Message Format:** JSON
  ```json
  {
    "time": "2025-11-14 14:23:55.864251",
    "energy_random": 310
  }
  ```

## Additional Options

### Subscribe to all topics (wildcard)
```bash
docker compose exec mqtt-broker mosquitto_sub -h localhost -t "#" -v
```

### Subscribe with JSON formatting (using jq)
```bash
docker compose exec mqtt-broker mosquitto_sub -h localhost -t "sensors/data" | jq .
```

### Save messages to a file
```bash
docker compose exec mqtt-broker mosquitto_sub -h localhost -t "sensors/data" -v > mqtt_messages.log
```

## Troubleshooting

If you see "Connection refused":
1. Make sure the MQTT broker is running: `docker compose ps mqtt-broker`
2. Check that port 1883 is accessible: `docker compose ps`
3. Restart the broker if needed: `docker compose restart mqtt-broker`

If no messages are appearing:
1. Check if the client is publishing: `docker compose logs client`
2. Verify the topic name matches: `sensors/data`
3. Check client logs: `tail -f client/logs/data_producer.log`

