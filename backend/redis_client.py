import os
import json
import redis.asyncio as redis

redis_host = os.environ.get('REDIS_HOST', 'localhost')
redis_client = redis.Redis(host=redis_host, port=6379, db=0)

async def add_key_value_redis(key, value, expire=None):
    # Convert dict/list to JSON string for storage
    if isinstance(value, (dict, list)):
        value = json.dumps(value)
    await redis_client.set(key, value)
    if expire:
        await redis_client.expire(key, expire)

async def get_value_redis(key):
    result = await redis_client.get(key)
    if result is None:
        return None
    
    # Decode bytes to string
    if isinstance(result, bytes):
        result = result.decode('utf-8')
    
    # Try to parse as JSON, return as-is if not valid JSON
    try:
        return json.loads(result)
    except (json.JSONDecodeError, TypeError):
        return result

async def delete_key_redis(key):
    await redis_client.delete(key)
