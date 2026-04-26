"""设备基础信息缓存：对应device_info表，处理设备静态信息缓存"""
import redis
from datetime import datetime
from modbus.utils.db_utils import db_utils
from modbus.config.redis_config import REDIS_CONFIG, CACHE_KEY_PREFIX, CACHE_EXPIRE

# 初始化Redis连接
redis_client = redis.Redis(**REDIS_CONFIG)

class DeviceInfoCache:
    CACHE_TYPE = "DEVICE_INFO"

    @staticmethod
    def sync_device_info_to_cache(device_code):
        """
        从数据库同步指定设备信息到缓存
        """
        # 1. 从device_info表查询数据（字段与表结构完全一致）
        sql = """
              SELECT id, device_code, device_name, device_description, device_type,
                     status, current_reading, cumulative_usage, unit, installation_location,
                     initial_reading, owner_id, created_by, updated_by, created_at, updated_at
              FROM device_info
              WHERE device_code = %s
              """
        device_data = db_utils.query(sql, (device_code,))
        if not device_data:
            print(f"设备{device_code}不存在，同步缓存失败")
            return False

        # 2. 转换数据格式（确保字段类型匹配Redis存储）
        data = device_data[0]
        # 日期时间字段转为字符串（Redis不支持datetime类型）
        data["created_at"] = data["created_at"].strftime("%Y-%m-%d %H:%M:%S") if data["created_at"] else ""
        data["updated_at"] = data["updated_at"].strftime("%Y-%m-%d %H:%M:%S") if data["updated_at"] else ""
        # 数值字段转为字符串（避免精度丢失）
        data["current_reading"] = str(data["current_reading"])
        data["cumulative_usage"] = str(data["cumulative_usage"])
        data["initial_reading"] = str(data["initial_reading"])

        # 3. 写入Redis Hash缓存
        cache_key = f"{CACHE_KEY_PREFIX[DeviceInfoCache.CACHE_TYPE]}{device_code}"
        redis_client.hset(cache_key, mapping=data)
        # 设置过期时间（-1表示永久）
        if CACHE_EXPIRE[DeviceInfoCache.CACHE_TYPE] > 0:
            redis_client.expire(cache_key, CACHE_EXPIRE[DeviceInfoCache.CACHE_TYPE])
        return True

    @staticmethod
    def get_device_info_from_cache(device_code):
        """
        从缓存获取指定设备信息
        """
        cache_key = f"{CACHE_KEY_PREFIX[DeviceInfoCache.CACHE_TYPE]}{device_code}"
        result = redis_client.hgetall(cache_key)
        # 转换字节类型为字符串
        return {k.decode(): v.decode() for k, v in result.items()} if result else None

    @staticmethod
    def batch_sync_online_devices():
        """
        批量同步所有在线设备（status=ONLINE）到缓存（系统启动时执行）
        """
        sql = """
              SELECT id, device_code, device_name, device_description, device_type,
                     status, current_reading, cumulative_usage, unit, installation_location,
                     initial_reading, owner_id, created_by, updated_by, created_at, updated_at
              FROM device_info
              WHERE status = 'ONLINE'
              """
        online_devices = db_utils.query(sql)
        if not online_devices:
            print("无在线设备，批量同步缓存结束")
            return 0

        success_count = 0
        for device in online_devices:
            # 格式转换
            device["created_at"] = device["created_at"].strftime("%Y-%m-%d %H:%M:%S") if device["created_at"] else ""
            device["updated_at"] = device["updated_at"].strftime("%Y-%m-%d %H:%M:%S") if device["updated_at"] else ""
            device["current_reading"] = str(device["current_reading"])
            device["cumulative_usage"] = str(device["cumulative_usage"])
            device["initial_reading"] = str(device["initial_reading"])

            # 写入缓存
            cache_key = f"{CACHE_KEY_PREFIX[DeviceInfoCache.CACHE_TYPE]}{device['device_code']}"
            redis_client.hset(cache_key, mapping=device)
            if CACHE_EXPIRE[DeviceInfoCache.CACHE_TYPE] > 0:
                redis_client.expire(cache_key, CACHE_EXPIRE[DeviceInfoCache.CACHE_TYPE])
            success_count += 1

        print(f"批量同步在线设备缓存完成：共{len(online_devices)}台，成功{success_count}台")
        return success_count

    @staticmethod
    def delete_device_info_cache(device_code):
        """删除指定设备的缓存（设备删除或信息变更时调用）"""
        cache_key = f"{CACHE_KEY_PREFIX[DeviceInfoCache.CACHE_TYPE]}{device_code}"
        return redis_client.delete(cache_key) > 0