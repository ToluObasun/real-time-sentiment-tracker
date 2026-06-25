# backend/app/api/websocket.py
# WebSocket manager handling connection registries and real-time dashboard broadcasts.

import logging
from fastapi import WebSocket
from app.services.redis_service import redis_service

logger = logging.getLogger("sentiment_system.websocket")

class ConnectionManager:
    """
    Manages active supervisor WebSocket connections and broadcasts real-time 
    AI updates consumed from Redis Pub/Sub.
    """
    def __init__(self):
        # List of active WebSocket connections
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """
        Accepts a new WebSocket connection and adds it to the registry.
        """
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New supervisor dashboard connected. Active connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """
        Removes a WebSocket connection from the registry.
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"Supervisor disconnected. Active connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """
        Sends a private message to a specific connection.
        """
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        """
        Broadcasts a JSON message to all currently connected supervisor client browsers.
        """
        if not self.active_connections:
            return
            
        logger.info(f"Broadcasting real-time update to {len(self.active_connections)} supervisors.")
        
        # Make a copy of the list to avoid modification during iteration
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception as e:
                # If a socket has closed unexpectedly, remove it and continue
                logger.warning(f"Failed to send message to connection: {e}. Cleaning connection...")
                self.disconnect(connection)

    async def listen_for_redis_updates(self):
        """
        Long-running background task that listens to the Redis channel 'updates'
        and broadcasts any incoming updates to all WebSocket clients.
        """
        logger.info("Initializing WebSocket-Redis updates subscriber listener...")
        try:
            # Subscribe to the Redis updates channel and loop over incoming messages
            async for update_message in redis_service.subscribe("updates"):
                logger.info(f"Received update from Redis: {update_message.get('message_id')}")
                # Broadcast the message to all connected supervisors
                await self.broadcast(update_message)
        except Exception as e:
            logger.error(f"Error in WebSocket updates listener loop: {e}")

# Create a singleton manager instance
websocket_manager = ConnectionManager()
