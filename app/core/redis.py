if self._redis_client is None:
            try:
                self._connection_pool = redis.ConnectionPool(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    db=settings.REDIS_DB,
                    password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
                    decode_responses=True,
                    max_connections=20,
                    retry_on_timeout=True,
                    socket_keepalive=True,
                    socket_keepalive_options={},
                    health_check_interval=30
                )
                self._redis_client = redis.Redis(
                    connection_pool=self._connection_pool,
                    socket_connect_timeout=5,
                    socket_timeout=5
                )
                # Test connection
                self._redis_client.ping()
                logger.info("Redis connection established successfully")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {str(e)}")
                raise
        return self._redis_client
    
    def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """
        Set a key-value pair in Redis with optional expiration.
        
        Args:
            key: Redis key
            value: Value to store (will be JSON serialized if not string)
            expire: Expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            client = self._get_client()
            
            # Serialize value if it's not a string
            if not isinstance(value, str):
                value = json.dumps(value, default=str)
            
            result = client.set(key, value, ex=expire)
            return bool(result)
        except Exception as e:
            logger.error(f"Failed to set Redis key {key}: {str(e)}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get value from Redis by key.
        
        Args:
            key: Redis key
            default: Default value if key doesn't exist
            
        Returns:
            Value from Redis or default value
        """
        try:
            client = self._get_client()
            value = client.get(key)
            
            if value is None:
                return default
            
            # Try to deserialize JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        except Exception as e:
            logger.error(f"Failed to get Redis key {key}: {str(e)}")
            return default
    
    def delete(self, *keys: str) -> int:
        """
        Delete one or more keys from Redis.
        
        Args:
            keys: Redis keys to delete
            
        Returns:
            Number of keys deleted
        """
        try:
            client = self._get_client()
            return client.delete(*keys)
        except Exception as e:
            logger.error(f"Failed to delete Redis keys {keys}: {str(e)}")
            return 0
    
    def exists(self, key: str) -> bool:
        """
        Check if key exists in Redis.
        
        Args:
            key: Redis key
            
        Returns:
            True if key exists, False otherwise
        """
        try:
            client = self._get_client()
            return bool(client.exists(key))
        except Exception as e:
            logger.error(f"Failed to check Redis key existence {key}: {str(e)}")
            return False
    
    def expire(self, key: str, seconds: int) -> bool:
        """
        Set expiration time for a key.
        
        Args:
            key: Redis key
            seconds: Expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            client = self._get_client()
            return bool(client.expire(key, seconds))
        except Exception as e:
            logger.error(f"Failed to set expiration for Redis key {key}: {str(e)}")
            return False
    
    def ttl(self, key: str) -> int:
        """
        Get time to live for a key.
        
        Args:
            key: Redis key
            
        Returns:
            TTL in seconds, -1 if no expiration, -2 if key doesn't exist
        """
        try:
            client = self._get_client()
            return client.ttl(key)
        except Exception as e:
            logger.error(f"Failed to get TTL for Redis key {key}: {str(e)}")
            return -2
    
    def hset(self, key: str, field: str, value: Any) -> bool:
        """
        Set field in hash stored at key.
        
        Args:
            key: Redis key
            field: Hash field
            value: Value to store
            
        Returns:
            True if successful, False otherwise
        """
        try:
            client = self._get_client()
            
            if not isinstance(value, str):
                value = json.dumps(value, default=str)
            
            result = client.hset(key, field, value)
            return bool(result)
        except Exception as e:
            logger.error(f"Failed to hset Redis key {key} field {field}: {str(e)}")
            return False
    
    def hget(self, key: str, field: str, default: Any = None) -> Any:
        """
        Get field value from hash stored at key.
        
        Args:
            key: Redis key
            field: Hash field
            default: Default value if field doesn't exist
            
        Returns:
            Field value or default value
        """
        try:
            client = self._get_client()
            value = client.hget(key, field)
            
            if value is None:
                return default
            
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        except Exception as e:
            logger.error(f"Failed to hget Redis key {key} field {field}: {str(e)}")
            return default
    
    def hgetall(self, key: str) -> Dict[str, Any]:
        """
        Get all fields and values from hash stored at key.
        
        Args:
            key: Redis key
            
        Returns:
            Dictionary of field-value pairs
        """
        try:
            client = self._get_client()
            result = client.hgetall(key)
            
            # Try to deserialize JSON values
            parsed_result = {}
            for field, value in result.items():
                try:
                    parsed_result[field] = json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    parsed_result[field] = value
            
            return parsed_result
        except Exception as e:
            logger.error(f"Failed to hgetall Redis key {key}: {str(e)}")
            return {}
    
    def hdel(self, key: str, *fields: str) -> int:
        """
        Delete fields from hash stored at key.
        
        Args:
            key: Redis key
            fields: Hash fields to delete
            
        Returns:
            Number of fields deleted
        """
        try:
            client = self._get_client()
            return client.hdel(key, *fields)
        except Exception as e:
            logger.error(f"Failed to hdel Redis key {key} fields {fields}: {str(e)}")
            return 0
    
    def sadd(self, key: str, *values: str) -> int:
        """
        Add members to set stored at key.
        
        Args:
            key: Redis key
            values: Values to add to set
            
        Returns:
            Number of elements added
        """
        try:
            client = self._get_client()
            return client.sadd(key, *values)
        except Exception as e:
            logger.error(f"Failed to sadd Redis key {key}: {str(e)}")
            return 0
    
    def srem(self, key: str, *values: str) -> int:
        """
        Remove members from set stored at key.
        
        Args:
            key: Redis key
            values: Values to remove from set
            
        Returns:
            Number of elements removed
        """
        try:
            client = self._get_client()
            return client.srem(key, *values)
        except Exception as e:
            logger.error(f"Failed to srem Redis key {key}: {str(e)}")
            return 0
    
    def smembers(self, key: str) -> set:
        """
        Get all members of set stored at key.
        
        Args:
            key: Redis key
            
        Returns:
            Set of members
        """
        try:
            client = self._get_client()
            return client.smembers(key)
        except Exception as e:
            logger.error(f"Failed to smembers Redis key {key}: {str(e)}")
            return set()
    
    def sismember(self, key: str, value: str) -> bool:
        """
        Check if value is member of set stored at key.
        
        Args:
            key: Redis key
            value: Value to check
            
        Returns:
            True if member exists, False otherwise
        """
        try:
            client = self._get_client()
            return bool(client.sismember(key, value))
        except Exception as e:
            logger.error(f"Failed to sismember Redis key {key}: {str(e)}")
            return False
    
    def incr(self, key: str, amount: int = 1) -> int:
        """
        Increment value stored at key.
        
        Args:
            key: Redis key
            amount: Amount to increment by
            
        Returns:
            New value after increment
        """
        try:
            client = self._get_client()
            return client.incr(key, amount)
        except Exception as e:
            logger.error(f"Failed to incr Redis key {key}: {str(e)}")
            return 0
    
    def decr(self, key: str, amount: int = 1) -> int:
        """
        Decrement value stored at key.
        
        Args:
            key: Redis key
            amount: Amount to decrement by
            
        Returns:
            New value after decrement
        """
        try:
            client = self._get_client()
            return client.decr(key, amount)
        except Exception as e:
            logger.error(f"Failed to decr Redis key {key}: {str(e)}")
            return 0
    
    def flushall(self) -> bool:
        """
        Clear all keys from all databases.
        WARNING: Use with caution in production.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            client = self._get_client()
            result = client.flushall()
            return bool(result)
        except Exception as e:
            logger.error(f"Failed to flushall Redis: {str(e)}")
            return False
    
    def close(self):
        """Close Redis connection."""
        try:
            if self._connection_pool:
                self._connection_pool.disconnect()
                self._connection_pool = None
            self._redis_client = None
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {str(e)}")


class SessionManager:
    """Redis-based session management."""
    
    def __init__(self, redis_client: RedisClient):
        self.redis_client = redis_client
        self.session_prefix = "session:"
        self.default_expire = 86400  # 24 hours
    
    def create_session(self, user_id: str, session_data: Dict[str, Any], expire: Optional[int] = None) -> str:
        """
        Create a new session.
        
        Args:
            user_id: User ID
            session_data: Session data to store
            expire: Session expiration in seconds
            
        Returns:
            Session ID
        """
        import uuid
        session_id = str(uuid.uuid4())
        session_key = f"{self.session_prefix}{session_id}"
        
        session_data.update({
            "user_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
            "last_accessed": datetime.utcnow().isoformat()
        })
        
        expire_time = expire or self.default_expire
        success = self.redis_client.set(session_key, session_data, expire_time)
        
        if success:
            return session_id
        else:
            raise Exception("Failed to create session")
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session data by session ID.
        
        Args:
            session_id: Session ID
            
        Returns:
            Session data or None if not found
        """
        session_key = f"{self.session_prefix}{session_id}"
        session_data = self.redis_client.get(session_key)
        
        if session_data:
            # Update last accessed time
            session_data["last_accessed"] = datetime.utcnow().isoformat()
            self.redis_client.set(session_key, session_data, self.redis_client.ttl(session_key))
            
        return session_data
    
    def update_session(self, session_id: str, data: Dict[str, Any]) -> bool:
        """
        Update session data.
        
        Args:
            session_id: Session ID
            data: Data to update
            
        Returns:
            True if successful, False otherwise
        """
        session_key = f"{self.session_prefix}{session_id}"
        session_data = self.redis_client.get(session_key)
        
        if session_data:
            session_data.update(data)
            session_data["last_accessed"] = datetime.utcnow().isoformat()
            ttl = self.redis_client.ttl(session_key)
            return self.redis_client.set(session_key, session_data, ttl if ttl > 0 else self.default_expire)
        
        return False
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete session.
        
        Args:
            session_id: Session ID
            
        Returns:
            True if successful, False otherwise
        """
        session_key = f"{self.session_prefix}{session_id}"
        return bool(self.redis_client.delete(session_key))
    
    def extend_session(self, session_id: str, expire: Optional[int] = None) -> bool:
        """
        Extend session expiration time.
        
        Args:
            session_id: Session ID
            expire: New expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        session_key = f"{self.session_prefix}{session_id}"
        expire_time = expire or self.default_expire
        return self.redis_client.expire(session_key, expire_time)


class CacheManager:
    """Redis-based caching utilities."""
    
    def __init__(self, redis_client: RedisClient):
        self.redis_client = redis_client
        self.cache_prefix = "cache:"
    
    def get_or_set(self, key: str, func, expire: Optional[int] = None, *args, **kwargs) -> Any:
        """
        Get cached value or set it using the provided function.
        
        Args:
            key: Cache key
            func: Function to call if cache miss
            expire: Cache expiration in seconds
            args: Function arguments
            kwargs: Function keyword arguments
            
        Returns:
            Cached or computed value
        """
        cache_key = f"{self.cache_prefix}{key}"
        cached_value = self.redis_client.get(cache_key)
        
        if cached_value is not None:
            return cached_value
        
        # Cache miss - compute value
        try:
            computed_value = func(*args, **kwargs)
            self.redis_client.set(cache_key, computed_value, expire)
            return computed_value
        except Exception as e:
            logger.error(f"Error computing cache value for key {key}: {str(e)}")
            raise
    
    def invalidate(self, key: str) -> bool:
        """
        Invalidate cache entry.
        
        Args:
            key: Cache key
            
        Returns:
            True if successful, False otherwise
        """
        cache_key = f"{self.cache_prefix}{key}"
        return bool(self.redis_client.delete(cache_key))
    
    def invalidate_pattern(self, pattern: str) -> int:
        """
        Invalidate cache entries matching pattern.
        
        Args:
            pattern: Key pattern (e.g., "user:*")
            
        Returns:
            Number of keys deleted
        """
        try:
            client = self.redis_client._get_client()
            cache_pattern = f"{self.cache_prefix}{pattern}"
            keys = client.keys(cache_pattern)
            if keys:
                return client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Error invalidating cache pattern {pattern}: {str(e)}")
            return 0


# Global Redis instances
redis_client = RedisClient()
session_manager = SessionManager(redis_client)
cache_manager = CacheManager(redis_client)


def get_redis() -> RedisClient:
    """Get Redis client instance."""
    return redis_client


def get_session_manager() -> SessionManager:
    """Get session manager instance."""
    return session_manager


def get_cache_manager() -> CacheManager:
    """Get cache manager instance."""
    return cache_manager