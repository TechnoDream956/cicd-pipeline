import pytest
import sys
import os
from unittest.mock import patch, MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

@pytest.fixture
def client():
    mock_table = MagicMock()
    mock_table.scan.return_value = {'Items': []}
    mock_table.get_item.return_value = {}
    with patch('boto3.resource') as mock_boto:
        mock_dynamodb = MagicMock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto.return_value = mock_dynamodb
        from main import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
