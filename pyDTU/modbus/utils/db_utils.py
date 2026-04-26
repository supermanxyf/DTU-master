"""
数据库连接工具：封装MySQL连接与查询（基于water_monitoring数据库）
"""
import pymysql
from pymysql.cursors import DictCursor

# 数据库配置（与water_monitoring(3).docx中system_config表一致）
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "test",
    "password": "123456",
    "db": "water_monitoring",
    "charset": "utf8mb4",
    "cursorclass": DictCursor  # 返回字典格式结果（便于映射缓存字段）
}

class DBUtils:
    def __init__(self):
        self.conn = None
        self.cursor = None

    def connect(self):
        """
        建立数据库连接
        """
        try:
            self.conn = pymysql.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            return True
        except Exception as e:
            print(f"数据库连接失败：{str(e)}")
            return False

    def query(self, sql, params=None):
        """
        执行查询语句（返回字典列表）
        """
        if not self.connect():
            return []
        try:
            self.cursor.execute(sql, params or ())
            result = self.cursor.fetchall()
            return result
        except Exception as e:
            print(f"查询失败：{str(e)} | SQL: {sql}")
            return []
        finally:
            self.close()

    def execute(self, sql, params=None):
        """
        执行增删改语句（返回影响行数）
        """
        if not self.connect():
            return 0
        try:
            rows = self.cursor.execute(sql, params or ())
            self.conn.commit()
            return rows
        except Exception as e:
            self.conn.rollback()
            print(f"执行失败：{str(e)} | SQL: {sql}")
            return 0
        finally:
            self.close()

    def close(self):
        """
        关闭数据库连接
        """
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

# 单例模式（避免重复创建连接）
db_utils = DBUtils()

if __name__ == "__main__":
    # 测试查询device_info表（需确保water_monitoring数据库已创建）
    test_data = db_utils.query("SELECT device_code FROM device_info LIMIT 1")
    if test_data:
        print("✅ 数据库连接成功！")
        print(f"设备示例：{test_data[0]['device_code']}")
    else:
        print("❌ 数据库查询失败（可能表未创建或数据为空）")