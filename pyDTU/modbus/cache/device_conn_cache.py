"""
设备连接配置缓存：
对应device_connection表
适配Modbus RTU通信参数
"""
import redis
from datetime import datetime
from modbus.utils.db_utils import db_utils
from modbus.config.redis_config import REDIS_CONFIG, CACHE_KEY_PREFIX, CACHE_EXPIRE

# 初始化Redis客户端
redis_client = redis.Redis(**REDIS_CONFIG)

class DeviceConnCache:
    CACHE_TYPE = "DEVICE_CONN"

    @staticmethod
    def sync_device_conn_to_cache(device_code):
        """
        从数据库同步指定设备的连接配置到缓存（支持Modbus RTU参数）
        """
        # 1. 从device_connection表查询数据（包含Modbus关键参数）
        sql = """
              SELECT device_code, baud_rate, data_bits, stop_bits, parity,
                     protocol_type, ip_address, port, sim_card_number, created_at, updated_at
              FROM device_connection
              WHERE device_code = %s
              """
        conn_data = db_utils.query(sql, (device_code,))
        if not conn_data:
            print(f"设备{device_code}连接配置不存在，同步缓存失败")
            return False

        # 2. 转换数据格式（确保Modbus参数可直接使用）
        data = conn_data[0]
        # 日期字段转字符串
        data["created_at"] = data["created_at"].strftime("%Y-%m-%d %H:%M:%S") if data["created_at"] else ""
        data["updated_at"] = data["updated_at"].strftime("%Y-%m-%d %H:%M:%S") if data["updated_at"] else ""
        # 数值字段转字符串（避免Redis存储类型问题）
        data["baud_rate"] = str(data["baud_rate"])
        data["data_bits"] = str(data["data_bits"])
        data["stop_bits"] = str(data["stop_bits"])
        data["port"] = str(data["port"]) if data["port"] else ""

        # 3. 写入Redis Hash缓存
        cache_key = f"{CACHE_KEY_PREFIX[DeviceConnCache.CACHE_TYPE]}{device_code}"
        redis_client.hset(cache_key, mapping=data)
        # 设置过期时间（-1表示永久）
        if CACHE_EXPIRE[DeviceConnCache.CACHE_TYPE] > 0:
            redis_client.expire(cache_key, CACHE_EXPIRE[DeviceConnCache.CACHE_TYPE])
        return True

    @staticmethod
    def get_device_conn_from_cache(device_code):
        """
        从缓存获取设备连接配置（供Modbus RTU客户端初始化使用）
        """
        cache_key = f"{CACHE_KEY_PREFIX[DeviceConnCache.CACHE_TYPE]}{device_code}"
        conn_info = redis_client.hgetall(cache_key)
        if not conn_info:
            print(f"未找到设备{device_code}的连接缓存，自动同步数据库")
            # 缓存不存在时自动同步数据库
            if DeviceConnCache.sync_device_conn_to_cache(device_code):
                conn_info = redis_client.hgetall(cache_key)
                if not conn_info:
                    return None
            else:
                return None
        # 转换字节类型为字符串，并转换数值类型（Modbus客户端需要int类型参数）
        conn_info = {k.decode(): v.decode() for k, v in conn_info.items()}
        conn_info["baud_rate"] = int(conn_info["baud_rate"])
        conn_info["data_bits"] = int(conn_info["data_bits"])
        conn_info["stop_bits"] = int(conn_info["stop_bits"])
        conn_info["port"] = int(conn_info["port"]) if conn_info["port"] else None
        return conn_info

    @staticmethod
    def batch_sync_all_conn_config():
        """
        批量同步所有设备的连接配置到缓存（系统启动时执行）
        """
        sql = """
              SELECT device_code, baud_rate, data_bits, stop_bits, parity,
                     protocol_type, ip_address, port, sim_card_number, created_at, updated_at
              FROM device_connection
              """
        all_conn = db_utils.query(sql)
        if not all_conn:
            print("无设备连接配置，批量同步缓存结束")
            return 0

        success_count = 0
        for conn in all_conn:
            # 格式转换
            conn["created_at"] = conn["created_at"].strftime("%Y-%m-%d %H:%M:%S") if conn["created_at"] else ""
            conn["updated_at"] = conn["updated_at"].strftime("%Y-%m-%d %H:%M:%S") if conn["updated_at"] else ""
            conn["baud_rate"] = str(conn["baud_rate"])
            conn["data_bits"] = str(conn["data_bits"])
            conn["stop_bits"] = str(conn["stop_bits"])
            conn["port"] = str(conn["port"]) if conn["port"] else ""

            # 写入缓存
            cache_key = f"{CACHE_KEY_PREFIX[DeviceConnCache.CACHE_TYPE]}{conn['device_code']}"
            redis_client.hset(cache_key, mapping=conn)
            if CACHE_EXPIRE[DeviceConnCache.CACHE_TYPE] > 0:
                redis_client.expire(cache_key, CACHE_EXPIRE[DeviceConnCache.CACHE_TYPE])
            success_count += 1

        print(f"批量同步设备连接缓存完成：共{len(all_conn)}台，成功{success_count}台")
        return success_count