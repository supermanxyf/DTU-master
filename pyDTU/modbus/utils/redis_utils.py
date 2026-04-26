"""
Redis通用工具：封装Redis基础操作，适配缓存场景
"""
import redis
import json
from modbus.config.redis_config import REDIS_CONFIG, CACHE_KEY_PREFIX, CACHE_EXPIRE

class RedisUtils:
    def __init__(self):
        # 修复拼写错误：ConnectionPool（原ConnectionPooL）
        self.pool = redis.ConnectionPool(**REDIS_CONFIG)
        self.client = redis.Redis(connection_pool=self.pool)

    def get_cache_key(self, cache_type, unique_id):
        """
        生成统一格式的缓存键
        """
        prefix = CACHE_KEY_PREFIX.get(cache_type)
        if not prefix:
            raise ValueError(f"不支持的缓存类型：{cache_type}")
        return f"{prefix}{unique_id}"

    def set_hash_cache(self, cache_type, unique_id, data):
        """
        设置Hash类型缓存
        """
        cache_key = self.get_cache_key(cache_type, unique_id)
        try:
            self.client.hset(cache_key, mapping=data)
            expire = CACHE_EXPIRE.get(cache_type)
            if expire > 0:
                self.client.expire(cache_key, expire)
            return True
        except Exception as e:
            print(f"Hash缓存写入失败：{str(e)} | Key: {cache_key}")
            return False

    def get_hash_cache(self, cache_type, unique_id):
        """
        获取Hash类型缓存
        """
        cache_key = self.get_cache_key(cache_type, unique_id)
        try:
            result = self.client.hgetall(cache_key)
            # 若REDIS_CONFIG中decode_responses=False，需手动解码（避免bytes类型）
            if not REDIS_CONFIG.get("decode_responses", False):
                return {k.decode(): v.decode() for k, v in result.items()} if result else None
            return result if result else None
        except Exception as e:
            print(f"Hash缓存读取失败：{str(e)} | Key: {cache_key}")
            return None

    def set_sorted_set_cache(self, cache_type, unique_id, data_list, score_key):
        """
        设置Sorted Set缓存
        """
        cache_key = self.get_cache_key(cache_type, unique_id)
        try:
            pipe = self.client.pipeline()
            for data in data_list:
                score = data.get(score_key)
                if not score:
                    continue
                pipe.zadd(cache_key, {json.dumps(data): score})
            pipe.execute()
            expire = CACHE_EXPIRE.get(cache_type)
            if expire > 0:
                self.client.expire(cache_key, expire)
            return True
        except Exception as e:
            print(f"Sorted Set缓存写入失败：{str(e)} | Key: {cache_key}")
            return False

    def get_sorted_set_cache(self, cache_type, unique_id, start=0, end=-1, reverse=True):
        """
        获取Sorted Set缓存
        """
        cache_key = self.get_cache_key(cache_type, unique_id)
        try:
            if reverse:
                result = self.client.zrevrange(cache_key, start, end, withscores=False)
            else:
                result = self.client.zrange(cache_key, start, end, withscores=False)
            # 解码JSON字符串和bytes类型
            if not REDIS_CONFIG.get("decode_responses", False):
                result = [item.decode() for item in result] if result else []
            return [json.loads(item) for item in result] if result else None
        except Exception as e:
            print(f"Sorted Set缓存读取失败：{str(e)} | Key: {cache_key}")
            return None

    def delete_cache(self, cache_type, unique_id):
        """
        删除指定缓存
        """
        cache_key = self.get_cache_key(cache_type, unique_id)
        try:
            return self.client.delete(cache_key) > 0
        except Exception as e:
            print(f"缓存删除失败：{str(e)} | Key: {cache_key}")
            return False

# 单例模式（供其他模块调用）
redis_utils = RedisUtils()