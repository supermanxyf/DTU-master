"""Redis配置：新增CAN数据缓存前缀与过期时间"""
REDIS_CONFIG = {
    "host": "localhost",
    "port": 6379,
    "db": 0,
    "password": "",
    "decode_responses": False,
    "socket_timeout": 3
}

# 缓存键前缀（新增CAN相关）
CACHE_KEY_PREFIX = {
    "DEVICE_CONN": "dtu:conn:",
    "DEVICE_INFO": "dtu:info:",
    "RAW_DATA": "dtu:raw:",
    "CAN_DATA": "dtu:can:"  # CAN总线数据缓存前缀
}

# 缓存过期时间（秒，-1表示永久）
CACHE_EXPIRE = {
    "DEVICE_CONN": 3600,
    "DEVICE_INFO": 86400,
    "RAW_DATA": 604800,  # 7天
    "CAN_DATA": 604800   # CAN数据缓存7天
}