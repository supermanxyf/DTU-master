"""
Redis连接测试脚本：验证Redis服务是否可达
"""
import redis
from modbus.config.redis_config import REDIS_CONFIG

def test_redis_connection():
    try:
        # 创建Redis客户端
        r = redis.Redis(**REDIS_CONFIG)
        # 测试连接（ping成功表示连接正常）
        response = r.ping()
        if response:
            print("✅ Redis连接成功！")
            print(f"当前Redis数据库编号：{REDIS_CONFIG['db']}")
            print(f"Redis服务器版本：{r.info()['redis_version']}")
            return True
    except redis.exceptions.ConnectionError as e:
        print(f"❌ Redis连接失败：{e}")
        print("请检查：1. Redis服务是否启动；2. host/port是否正确；3. 防火墙是否开放6379端口")
    except redis.exceptions.AuthenticationError as e:
        print(f"❌ Redis认证失败：{e}")
        print("请检查redis_config.py中的password是否正确")
    except Exception as e:
        print(f"❌ 未知错误：{e}")
    return False

if __name__ == "__main__":
    test_redis_connection()