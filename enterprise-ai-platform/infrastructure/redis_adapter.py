"""
Redis adapter for caching, short-term memory, and session management.
"""
import json
import redis.asyncio as redis
from typing import Any, Optional, List
from datetime import timedelta

class RedisAdapter:
    """Async Redis adapter for enterprise AI platform."""
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.redis = redis.Redis(host=host, port=port, db=db, decode_responses=True)
        self._connected = False
    
    async def connect(self):
        """Establish connection."""
        await self.redis.ping()
        self._connected = True
    
    async def close(self):
        """Close connection."""
        await self.redis.close()
        self._connected = False
    
    # Session Management
    async def get_session(self, session_id: str) -> Optional[dict]:
        """Retrieve conversation session."""
        data = await self.redis.get(f"session:{session_id}")
        return json.loads(data) if data else None
    
    async def save_session(self, session_id: str, data: dict, ttl: int = 3600):
        """Save conversation session with TTL."""
        await self.redis.setex(
            f"session:{session_id}",
            timedelta(seconds=ttl),
            json.dumps(data)
        )
    
    async def add_message_to_session(self, session_id: str, role: str, content: str):
        """Append message to session history."""
        key = f"session:{session_id}:messages"
        message = {"role": role, "content": content}
        await self.redis.rpush(key, json.dumps(message))
        await self.redis.expire(key, timedelta(hours=1))
    
    async def get_session_messages(self, session_id: str) -> List[dict]:
        """Get all messages in a session."""
        key = f"session:{session_id}:messages"
        messages = await self.redis.lrange(key, 0, -1)
        return [json.loads(m) for m in messages]
    
    # Caching
    async def cache_get(self, key: str) -> Optional[Any]:
        """Get cached value."""
        data = await self.redis.get(f"cache:{key}")
        return json.loads(data) if data else None
    
    async def cache_set(self, key: str, value: Any, ttl: int = 300):
        """Cache value with TTL (default 5 min)."""
        await self.redis.setex(
            f"cache:{key}",
            timedelta(seconds=ttl),
            json.dumps(value)
        )
    
    async def cache_delete(self, key: str):
        """Delete cached value."""
        await self.redis.delete(f"cache:{key}")
    
    # User Preferences (Short-term memory)
    async def get_user_preference(self, user_id: str, key: str) -> Optional[str]:
        """Get specific user preference."""
        return await self.redis.hget(f"user:{user_id}:prefs", key)
    
    async def set_user_preference(self, user_id: str, key: str, value: str):
        """Set user preference."""
        await self.redis.hset(f"user:{user_id}:prefs", key, value)
    
    # Active Sessions Tracking
    async def add_active_session(self, user_id: str, session_id: str):
        """Track active session for user."""
        await self.redis.sadd(f"user:{user_id}:active_sessions", session_id)
    
    async def remove_active_session(self, user_id: str, session_id: str):
        """Remove active session."""
        await self.redis.srem(f"user:{user_id}:active_sessions", session_id)
    
    async def get_active_sessions(self, user_id: str) -> List[str]:
        """Get all active sessions for user."""
        return list(await self.redis.smembers(f"user:{user_id}:active_sessions"))

# Singleton instance
redis_adapter = RedisAdapter()
