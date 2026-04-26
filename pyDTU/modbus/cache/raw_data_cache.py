"""
原始数据缓存：对应raw_data表，按时间排序存储（适配Modbus采集数据）
"""
import time
from datetime import datetime
from modbus.utils.db_utils import db_utils
from modbus.utils.redis_utils import redis_utils

class RawDataCache:
    CACHE_TYPE = "RAW_DATA"
    SCORE_KEY = "collect_timestamp"

    @staticmethod
    def sync_raw_data_to_cache(device_code, start_time=None, end_time=None):
        """
        从数据库同步指定设备的原始数据到缓存
        """
        if not start_time:
            start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not end_time:
            end_time = (datetime.now() - datetime.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
        sql = """
              SELECT id, device_code, raw_value, collect_time, created_at, updated_at
              FROM raw_data
              WHERE device_code = %s AND collect_time BETWEEN %s AND %s
              ORDER BY collect_time DESC
              """
        raw_data_list = db_utils.query(sql, (device_code, end_time, start_time))
        if not raw_data_list:
            print(f"设备{device_code}在{end_time}~{start_time}无原始数据，同步缓存失败")
            return False

        # 2. 处理数据：添加时间戳
        processed_data = []
        for data in raw_data_list:
            collect_timestamp = int(time.mktime(data["collect_time"].timetuple()))
            processed_data.append({
                "id": data["id"],
                "device_code": data["device_code"],
                "raw_value": str(data["raw_value"]),
                "collect_time": data["collect_time"].strftime("%Y-%m-%d %H:%M:%S"),
                "collect_timestamp": collect_timestamp,
                "created_at": data["created_at"].strftime("%Y-%m-%d %H:%M:%S") if data["created_at"] else "",
                "updated_at": data["updated_at"].strftime("%Y-%m-%d %H:%M:%S") if data["updated_at"] else ""
            })

        # 3. 写入Sorted Set缓存
        return redis_utils.set_sorted_set_cache(
            cache_type=RawDataCache.CACHE_TYPE,
            unique_id=device_code,
            data_list=processed_data,
            score_key=RawDataCache.SCORE_KEY
        )

    @staticmethod
    def get_raw_data_from_cache(device_code, limit=10):
        """
        从缓存获取指定设备的最新N条原始数据
        """
        return redis_utils.get_sorted_set_cache(
            cache_type=RawDataCache.CACHE_TYPE,
            unique_id=device_code,
            start=0,
            end=limit-1,
            reverse=True
        )

    @staticmethod
    def add_new_raw_data_to_cache(raw_data):
        """
        新增原始数据到缓存
        """
        # 处理数据格式
        collect_timestamp = int(time.mktime(datetime.strptime(raw_data["collect_time"], "%Y-%m-%d %H:%M:%S").timetuple()))
        processed_data = [{
            "id": raw_data.get("id", ""),
            "device_code": raw_data["device_code"],
            "raw_value": str(raw_data["raw_value"]),
            "collect_time": raw_data["collect_time"],
            "collect_timestamp": collect_timestamp,
            "created_at": raw_data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            "updated_at": raw_data.get("updated_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        }]
        # 写入缓存
        return redis_utils.set_sorted_set_cache(
            cache_type=RawDataCache.CACHE_TYPE,
            unique_id=raw_data["device_code"],
            data_list=processed_data,
            score_key=RawDataCache.SCORE_KEY
        )

    @staticmethod
    def clean_expired_raw_data(device_code, keep_hours=24):
        """
        清理过期原始数据
        """
        cache_key = redis_utils.get_cache_key(RawDataCache.CACHE_TYPE, device_code)
        expire_timestamp = int(time.time()) - (keep_hours * 3600)
        try:
            deleted_count = redis_utils.client.zremrangebyscore(cache_key, 0, expire_timestamp)
            print(f"设备{device_code}清理过期原始数据：共删除{deleted_count}条")
            return deleted_count
        except Exception as e:
            print(f"清理设备{device_code}过期原始数据失败：{str(e)}")
            return 0