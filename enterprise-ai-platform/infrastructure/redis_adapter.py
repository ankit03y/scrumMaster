from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import redis.asyncio as redis
from typing import Any, Optional, List
from datetime import timedelta
import structlog

logger = structlog.get_logger()

class RedisAdapter:
    """Async Redis adapter for enterprise AI platform with error handling."""
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0, password: Optional[str] = None):
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self.redis: Optional[redis.Redis] = None
        self._connected = False
    
    async def connect(self):
        """Establish connection with error handling."""
        try:
            self.redis = redis.Redis(
                host=self.host, 
                port=self.port, 
                db=self.db, 
                password=self.password,
                decode_responses=True
            )
            await self.redis.ping()
            self._connected = True
            logger.info("redis_connected", host=self.host, port=self.port)
        except Exception as e:
            logger.error("redis_connection_failed", error=str(e))
            raise
    
    async def close(self):
        """Close connection."""
        if self.redis and not self.redis.connection_pool.is_closed():
            await self.redis.close()
            self._connected = False
            logger.info("redis_disconnected")
    
    # Session Management
    async def get_session(self, session_id: str) -> Optional[dict]:
        """Retrieve conversation session."""
        try:
            data = await self.redis.get(f"session:{session_id}")
            return json.loads(data) if data else None
        except Exception as e:
            logger.error("redis_get_session_failed", error=str(e))
            return None
    
    async def save_session(self, session_id: str, data: dict, ttl: int = 3600):
        """Save conversation session with TTL."""
        try:
            await self.redis.setex(
                f"session:{session_id}",
                timedelta(seconds=ttl),
                json.dumps(data)
            )
        except Exception as e:
            logger.error("redis_save_session_failed", error=str(e))
            raise
    
    async def add_message_to_session(self, session_id: str, role: str, content: str):
        """Append message to session history."""
        try:
            key = f"session:{session_id}:messages"
            message = {"role": role, "content": content}
            await self.redis.rpush(key, json.dumps(message))
            await self.redis.expire(key, timedelta(hours=1))
        except Exception as e:
            logger.error("redis_add_message_failed", error=str(e))
            raise
    
    async def get_session_messages(self, session_id: str) -> List[dict]:
        """Get all messages in a session."""
        try:
            key = f"session:{session_id}:messages"
            messages = await self.redis.lrange(key, 0, -1)
            return [json.loads(m) for m in messages]
        except Exception as e:
            logger.error("redis_get_messages_failed", error=str(e))
            return []
    
    # Caching
    async def cache_get(self, key: str) -> Optional[Any]:
        """Get cached value."""
        try:
            data = await self.redis.get(f"cache:{key}")
            return json.loads(data) if data else None
        except Exception as e:
            logger.error("redis_cache_get_failed", error=str(e))
            return None
    
    async def cache_set(self, key: str, value: Any, ttl: int = 300):
        """Cache value with TTL (default 5 min)."""
        try:
            await self.redis.setex(
                f"cache:{key}",
                timedelta(seconds=ttl),
                json.dumps(value)
            )
        except Exception as e:
            logger.error("redis_cache_set_failed", error=str(e))
            raise
    
    async def cache_delete(self, key: str):
        """Delete cached value."""
        try:
            await self.redis.delete(f"cache:{key}")
        except Exception as e:
            logger.error("redis_cache_delete_failed", error=str(e))
            raise
    
    # User Preferences (Short-term memory)
    async def get_user_preference(self, user_id: str, key: str) -> Optional[str]:
        """Get specific user preference."""
        try:
            return await self.redis.hget(f"user:{user_id}:prefs", key)
        except Exception as e:
            logger.error("redis_get_preference_failed", error=str(e))
            return None
    
    async def set_user_preference(self, user_id: str, key: str, value: str):
        """Set user preference."""
        try:
            await self.redis.hset(f"user:{user_id}:prefs", key, value)
        except Exception as e:
            logger.error("redis_set_preference_failed", error=str(e))
            raise
    
    # Active Sessions Tracking
    async def add_active_session(self, user_id: str, session_id: str):
        """Track active session for user."""
        try:
            await self.redis.sadd(f"user:{user_id}:active_sessions", session_id)
        except Exception as e:
            logger.error("redis_add_active_session_failed", error=str(e))
            raise
    
    async def remove_active_session(self, user_id: str, session_id: str):
        """Remove active session."""
        try:
            await self.redis.srem(f"user:{user_id}:active_sessions", session_id)
        except Exception as e:
            logger.error("redis_remove_active_session_failed", error=str(e))
            raise
    
    async def get_active_sessions(self, user_id: str) -> List[str]:
        """Get all active sessions for user."""
        try:
            return list(await self.redis.smembers(f"user:{user_id}:active_sessions"))
        except Exception as e:
            logger.error("redis_get_active_sessions_failed", error=str(e))
            return []


# Factory function - no more hardcoded singleton
def create_redis_adapter(host: str = None, port: int = None, db: int = None, password: str = None) -> RedisAdapter:
    """Create Redis adapter with configuration from environment or defaults."""
    import os
    return RedisAdapter(
        host=host or os.getenv("REDIS_HOST", "localhost"),
        port=port or int(os.getenv("REDIS_PORT", "6379")),
        db=db or int(os.getenv("REDIS_DB", "0")),
        password=password or os.getenv("REDIS_PASSWORD")
    )
