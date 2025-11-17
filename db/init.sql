CREATE TABLE IF NOT EXISTS sensor_data (
    meter_id INT,
    value FLOAT,
    label VARCHAR(50),
    timestamp TIMESTAMP
);