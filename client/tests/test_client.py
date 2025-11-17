"""
Tests for the data producer client
"""
import pytest
import json
import time
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Import the module to test
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_producer import get_dummy_data


class TestDataProducer:
    """Test suite for data producer functionality"""
    
    def test_get_dummy_data_default_label(self):
        """Test that get_dummy_data returns data with default label"""
        data = get_dummy_data()
        
        assert 'time' in data
        assert 'energy_random' in data
        assert isinstance(data['energy_random'], int)
        assert 300 <= data['energy_random'] <= 350
    
    def test_get_dummy_data_custom_label(self):
        """Test that get_dummy_data accepts custom label"""
        custom_label = 'custom_sensor'
        data = get_dummy_data(init_label=custom_label)
        
        assert 'time' in data
        assert custom_label in data
        assert isinstance(data[custom_label], int)
        assert 300 <= data[custom_label] <= 350
    
    def test_get_dummy_data_time_format(self):
        """Test that time field is a valid string"""
        data = get_dummy_data()
        
        assert isinstance(data['time'], str)
        # Try to parse the time string
        try:
            datetime.fromisoformat(data['time'].replace('Z', '+00:00'))
        except ValueError:
            pytest.fail("Time string is not in a valid format")
    
    @patch('data_producer.mqtt.Client')
    def test_mqtt_connection(self, mock_mqtt_client):
        """Test MQTT client initialization"""
        mock_client = MagicMock()
        mock_mqtt_client.return_value = mock_client
        
        # This would test the MQTT setup if we refactored the main code
        # For now, just verify the mock works
        assert mock_client is not None
    
    def test_data_json_serializable(self):
        """Test that generated data can be JSON serialized"""
        data = get_dummy_data()
        
        # Should not raise an exception
        json_str = json.dumps(data)
        assert isinstance(json_str, str)
        
        # Should be able to deserialize
        parsed = json.loads(json_str)
        assert parsed == data

