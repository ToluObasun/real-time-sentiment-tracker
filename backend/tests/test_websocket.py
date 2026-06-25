# backend/tests/test_websocket.py
# Unit tests for the WebSocket ConnectionManager.

import sys
import os
import pytest
from unittest.mock import AsyncMock, MagicMock

# Add parent directory to path so python can find the `app` package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.api.websocket import ConnectionManager

@pytest.mark.anyio
async def test_websocket_manager_connect_disconnect():
    """
    Verifies that the ConnectionManager registers new connections
    and unregisters them on client disconnect.
    """
    manager = ConnectionManager()
    
    # Mock a FastAPI WebSocket client
    mock_ws = AsyncMock()
    
    # 1. Connect socket
    await manager.connect(mock_ws)
    assert mock_ws in manager.active_connections
    assert len(manager.active_connections) == 1
    mock_ws.accept.assert_called_once()
    
    # 2. Disconnect socket
    manager.disconnect(mock_ws)
    assert mock_ws not in manager.active_connections
    assert len(manager.active_connections) == 0

@pytest.mark.anyio
async def test_websocket_manager_broadcast():
    """
    Verifies that ConnectionManager broadcasts JSON messages 
    to all active supervisor sockets.
    """
    manager = ConnectionManager()
    
    # Mock two supervisor client sockets
    ws_client_1 = AsyncMock()
    ws_client_2 = AsyncMock()
    
    # Add to active connection pool
    manager.active_connections.append(ws_client_1)
    manager.active_connections.append(ws_client_2)
    
    # Broadcast sentiment update
    payload = {"message": "Test WebSocket broadcast message"}
    await manager.broadcast(payload)
    
    # Assert message sent to both clients
    ws_client_1.send_json.assert_called_once_with(payload)
    ws_client_2.send_json.assert_called_once_with(payload)

@pytest.mark.anyio
async def test_websocket_manager_fault_tolerance():
    """
    Verifies that ConnectionManager remains fault-tolerant and removes 
    dead sockets if broadcasting raises a connection error.
    """
    manager = ConnectionManager()
    
    # Create one healthy client and one disconnected client that raises a socket error
    healthy_client = AsyncMock()
    dead_client = AsyncMock()
    dead_client.send_json.side_effect = Exception("WebSocket disconnected.")
    
    manager.active_connections.append(dead_client)
    manager.active_connections.append(healthy_client)
    
    # Broadcast message
    await manager.broadcast({"data": "test"})
    
    # Check that dead client was automatically disconnected from connection registry pool
    assert dead_client not in manager.active_connections
    assert healthy_client in manager.active_connections
    assert len(manager.active_connections) == 1
    
    # Verify the healthy client still received the broadcast
    healthy_client.send_json.assert_called_once()
