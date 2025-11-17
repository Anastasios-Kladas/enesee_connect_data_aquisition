"""
Tests for the DAQ (Data Acquisition) service
"""
import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Import the module to test
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from DAQ import fix_timestamp, fix_label, data_label_dict


class TestDAQTransformations:
    """Test suite for DAQ transformation functions"""
    
    def test_fix_timestamp_valid_string(self):
        """Test that fix_timestamp correctly formats valid timestamp strings"""
        row = {'time': '2024-01-01T12:00:00', 'energy_random': 310}
        result = fix_timestamp(row)
        
        assert 'time' in result
        assert isinstance(result['time'], str)
        # Should be in ISO format
        try:
            datetime.fromisoformat(result['time'].replace('Z', '+00:00'))
        except ValueError:
            pytest.fail("Timestamp is not in valid ISO format")
    
    def test_fix_timestamp_missing_time(self):
        """Test that fix_timestamp handles missing time field"""
        row = {'energy_random': 310}
        result = fix_timestamp(row)
        
        assert result == row  # Should return unchanged
    
    def test_fix_timestamp_invalid_format(self):
        """Test that fix_timestamp handles invalid timestamp gracefully"""
        row = {'time': 'invalid-timestamp', 'energy_random': 310}
        result = fix_timestamp(row)
        
        # Should still return the row (with warning logged)
        assert 'time' in result
    
    def test_fix_label_default_dict(self):
        """Test that fix_label uses default data_label_dict"""
        row = {'time': '2024-01-01T12:00:00', 'energy_random': 310}
        result = fix_label(row)
        
        assert 'energy_meter' in result
        assert result['energy_meter'] == 310
        assert 'energy_random' not in result
        assert 'time' in result
    
    def test_fix_label_custom_dict(self):
        """Test that fix_label accepts custom label dictionary"""
        custom_dict = {'sensor_a': 'sensor_b'}
        row = {'time': '2024-01-01T12:00:00', 'sensor_a': 100}
        result = fix_label(row, data_label_dict=custom_dict)
        
        assert 'sensor_b' in result
        assert result['sensor_b'] == 100
        assert 'sensor_a' not in result
    
    def test_fix_label_no_match(self):
        """Test that fix_label leaves unmatched keys unchanged"""
        row = {'time': '2024-01-01T12:00:00', 'other_sensor': 200}
        result = fix_label(row)
        
        assert 'other_sensor' in result
        assert result['other_sensor'] == 200
        assert 'time' in result
    
    def test_fix_label_preserves_other_fields(self):
        """Test that fix_label preserves fields not in the dictionary"""
        row = {
            'time': '2024-01-01T12:00:00',
            'energy_random': 310,
            'temperature': 25.5,
            'humidity': 60
        }
        result = fix_label(row)
        
        assert 'energy_meter' in result
        assert 'temperature' in result
        assert 'humidity' in result
        assert result['temperature'] == 25.5
        assert result['humidity'] == 60


class TestDAQDatabase:
    """Test suite for DAQ database functions"""
    
    @patch('DAQ.psycopg2.connect')
    def test_get_db_connection_docker(self, mock_connect):
        """Test database connection in Docker environment"""
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        
        with patch('os.path.exists', return_value=True):
            from DAQ import get_db_connection
            conn = get_db_connection()
            
            assert conn is not None
            mock_connect.assert_called_once()
            # Check that it uses 'db' as host in Docker
            call_args = mock_connect.call_args[1]
            assert call_args['host'] == 'db'
    
    @patch('DAQ.psycopg2.connect')
    def test_get_db_connection_local(self, mock_connect):
        """Test database connection in local environment"""
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        
        with patch('os.path.exists', return_value=False):
            from DAQ import get_db_connection
            conn = get_db_connection()
            
            assert conn is not None
            mock_connect.assert_called_once()
            # Check that it uses 'localhost' as host locally
            call_args = mock_connect.call_args[1]
            assert call_args['host'] == 'localhost'


class TestDAQIntegration:
    """Integration tests for DAQ processing pipeline"""
    
    def test_full_pipeline_transform(self):
        """Test the full transformation pipeline"""
        # Simulate raw data from MQTT
        raw_data = {
            'time': '2024-01-01T12:00:00',
            'energy_random': 310
        }
        
        # Apply transformations
        fixed_time = fix_timestamp(raw_data.copy())
        fixed_label = fix_label(fixed_time)
        
        # Verify final result
        assert 'time' in fixed_label
        assert 'energy_meter' in fixed_label
        assert fixed_label['energy_meter'] == 310
        assert 'energy_random' not in fixed_label
    
    def test_data_json_serializable(self):
        """Test that processed data can be JSON serialized"""
        raw_data = {
            'time': '2024-01-01T12:00:00',
            'energy_random': 310
        }
        
        fixed_time = fix_timestamp(raw_data.copy())
        fixed_label = fix_label(fixed_time)
        
        # Should be JSON serializable
        json_str = json.dumps(fixed_label)
        assert isinstance(json_str, str)
        
        parsed = json.loads(json_str)
        assert parsed == fixed_label

