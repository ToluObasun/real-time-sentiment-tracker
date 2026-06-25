# backend/app/services/redis_service.py
# Service for managing Redis connection and Pub/Sub message streaming.

import json
import logging
import redis.asyncio as aioredis  # Import the async-compatible Redis library
from app.core.config import settings

logger = logging.getLogger("sentiment_system.redis")

class RedisService:
    """
    Service to handle publishing and subscribing to Redis channels asynchronously.
    """
    def __init__(self):
        # Initialize the connection URL from settings
        self.redis_url = settings.REDIS_URL
        self.redis = None

    async def connect(self):
        """
        Creates an asynchronous connection client to the Redis server.
        """
        if not self.redis:
            try:
                # Create connection pool pointing to the Redis container
                self.redis = aioredis.from_url(
                    self.redis_url, 
                    encoding="utf-8", 
                    decode_responses=True
                )
                logger.info("Successfully connected to Redis.")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                raise e

    async def disconnect(self):
        """
        Closes the Redis client connection pool.
        """
        if self.redis:
            await self.redis.close()
            self.redis = None
            logger.info("Disconnected from Redis.")

    async def publish(self, channel: str, message_data: dict) -> bool:
        """
        Publishes a dictionary message to a specific Redis channel as a JSON string.
        """
        if not self.redis:
            await self.connect()
        try:
            # Convert python dictionary to JSON string
            serialized_message = json.dumps(message_data)
            # Publish to channel
            await self.redis.publish(channel, serialized_message)
            return True
        except Exception as e:
            logger.error(f"Error publishing message to channel {channel}: {e}")
            return False

    async def subscribe(self, channel: str):
        """
        Subscribes to a Redis channel and yields messages in real-time as they arrive.
        This is an asynchronous generator (uses 'yield').
        """
        if not self.redis:
            await self.connect()
        
        # Open a Pub/Sub client
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(channel)
        logger.info(f"Subscribed to Redis channel: '{channel}'")

        try:
            # Listen to the channel in a loop
            async for message in pubsub.listen():
                # Ignore the initial subscription confirmation message
                if message and message["type"] == "message":
                    try:
                        # Convert JSON string back to Python dictionary
                        parsed_data = json.loads(message["data"])
                        yield parsed_data
                    except json.JSONDecodeError as jde:
                        logger.error(f"Failed to decode Redis message: {jde}")
        except Exception as e:
            logger.error(f"Error in Redis subscription listener for '{channel}': {e}")
        finally:
            # Clean up and unsubscribe when done
            await pubsub.unsubscribe(channel)
            await pubsub.close()

# Create a singleton service instance
redis_service = RedisService()
