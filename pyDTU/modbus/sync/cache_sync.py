"""
缓存同步脚本：定时同步数据库数据到缓存（模拟版）
保留定时任务逻辑，移除数据库/Redis依赖，修复Ctrl+C退出和参数错误问题
"""
import time
import signal
import threading
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from typing import List, Dict

# 模拟缓存类（替代真实的缓存操作）
class MockDeviceInfoCache:
    @staticmethod
    def sync_device_info_to_cache(device_code: str):
        """模拟同步设备信息到缓存"""
        print(f"🔄 模拟同步设备信息：{device_code} → 缓存")
        # 模拟耗时操作
        time.sleep(0.1)

class MockDeviceConnCache:
    @staticmethod
    def sync_device_conn_to_cache(device_code: str):
        """模拟同步设备连接配置到缓存"""
        print(f"🔄 模拟同步设备连接配置：{device_code} → 缓存")
        time.sleep(0.1)

class MockRawDataCache:
    @staticmethod
    def sync_raw_data_to_cache(device_code: str, start_time: str, end_time: str):
        """模拟同步原始数据到缓存"""
        print(f"🔄 模拟同步原始数据：{device_code}（{start_time} ~ {end_time}）→ 缓存")
        time.sleep(0.2)

    @staticmethod
    def clean_expired_raw_data(device_code: str, keep_hours: int):
        """模拟清理过期原始数据"""
        print(f"🗑️  模拟清理过期数据：{device_code}（保留{keep_hours}小时）")
        time.sleep(0.1)

# 模拟数据库工具类（替代真实的DB操作）
class MockDBUtils:
    @staticmethod
    def query(sql: str, params: tuple = None) -> List[Dict]:
        """模拟数据库查询"""
        # 模拟不同SQL返回的设备列表
        if "device_info" in sql:
            # 模拟最近5分钟更新的设备
            return [{"device_code": f"W00{i}"} for i in range(1, 4)]  # W001-W003
        elif "device_connection" in sql:
            # 模拟最近5分钟更新的连接配置
            return [{"device_code": f"P00{i}"} for i in range(1, 3)]  # P001-P002
        elif "raw_data" in sql:
            # 模拟最近5分钟有数据的设备
            return [{"device_code": f"W00{i}"} for i in range(1, 5)]  # W001-W004
        else:
            # 模拟所有设备（清理过期数据用）
            return [{"device_code": f"W00{i}"} for i in range(1, 10)]  # W001-W009

# 全局模拟数据库工具实例
db_utils = MockDBUtils()

class CacheSyncService:
    # 线程事件：用于主线程和调度器线程通信
    shutdown_event = threading.Event()
    # 调度器实例
    scheduler = None

    @staticmethod
    def signal_handler(signum, frame):
        """信号处理器：捕获Ctrl+C并设置退出事件（修复版）"""
        print("\n\n⚠️  接收到中断信号（Ctrl+C），正在停止缓存同步服务...")
        CacheSyncService.shutdown_event.set()

    @staticmethod
    def sync_incremental_data():
        """模拟增量同步最近5分钟内更新的数据"""
        print(f"\n========================================")
        print(f"开始增量同步缓存：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("========================================")
        sync_time = (datetime.now() - timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S")
        print(f"同步时间范围：{sync_time} ~ 当前")

        # 1. 模拟增量同步设备信息
        print(f"\n[1/3] 同步设备信息（最近5分钟更新）：")
        device_sql = """SELECT device_code FROM device_info WHERE updated_at >= %s"""
        devices = db_utils.query(device_sql, (sync_time,))
        for device in devices:
            MockDeviceInfoCache.sync_device_info_to_cache(device["device_code"])

        # 2. 模拟增量同步设备连接配置
        print(f"\n[2/3] 同步设备连接配置（最近5分钟更新）：")
        conn_sql = """SELECT device_code FROM device_connection WHERE updated_at >= %s"""
        conn_devices = db_utils.query(conn_sql, (sync_time,))
        for device in conn_devices:
            MockDeviceConnCache.sync_device_conn_to_cache(device["device_code"])

        # 3. 模拟增量同步原始数据
        print(f"\n[3/3] 同步原始数据（最近5分钟更新）：")
        raw_sql = """SELECT DISTINCT device_code FROM raw_data WHERE collect_time >= %s"""
        raw_devices = db_utils.query(raw_sql, (sync_time,))
        for device in raw_devices:
            MockRawDataCache.sync_raw_data_to_cache(
                device_code=device["device_code"],
                start_time=sync_time,
                end_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )

        print(f"\n✅ 增量同步缓存完成：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("========================================\n")

    @staticmethod
    def clean_expired_data():
        """模拟清理过期缓存数据（每天凌晨2点执行）"""
        print(f"\n========================================")
        print(f"开始清理过期缓存：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("========================================")

        # 1. 模拟获取所有设备编号
        print(f"\n[1/2] 获取所有设备列表：")
        device_sql = """SELECT DISTINCT device_code FROM device_info"""
        devices = db_utils.query(device_sql)
        print(f"共获取到 {len(devices)} 台设备")

        # 2. 模拟清理每台设备的过期原始数据
        print(f"\n[2/2] 清理过期原始数据（保留24小时）：")
        for i, device in enumerate(devices, 1):
            print(f"({i}/{len(devices)}) ", end="")
            MockRawDataCache.clean_expired_raw_data(device["device_code"], keep_hours=24)

        print(f"\n✅ 过期缓存清理完成：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("========================================\n")

    @staticmethod
    def start_scheduled_sync():
        """启动定时同步任务（修复所有已知问题）"""
        # 注册信号处理器（确保在主线程执行）
        signal.signal(signal.SIGINT, CacheSyncService.signal_handler)
        signal.signal(signal.SIGTERM, CacheSyncService.signal_handler)

        # 初始化后台调度器（添加守护线程参数，确保能正常退出）
        CacheSyncService.scheduler = BackgroundScheduler(
            daemon=True,  # 设为守护线程，主线程退出时自动终止
            timezone="Asia/Shanghai"
        )

        # ========== 修复参数错误：使用正确的IntervalTrigger参数 ==========
        # 测试用配置：增量同步10秒一次，过期清理30秒后执行一次（方便快速测试）
        test_config = {
            "incremental_seconds": 10,  # 测试用：10秒一次增量同步
            "clean_delay_seconds": 30   # 测试用：30秒后执行一次清理
        }

        # 生产用配置（注释掉，实际使用时启用）
        # prod_config = {
        #     "incremental_minutes": 5,   # 生产用：5分钟一次增量同步
        #     "clean_hour": 2,            # 生产用：每天凌晨2点清理
        #     "clean_minute": 0
        # }

        # 添加「增量同步」任务（修复参数错误：使用seconds而不是interval）
        CacheSyncService.scheduler.add_job(
            func=CacheSyncService.sync_incremental_data,
            trigger="interval",
            seconds=test_config["incremental_seconds"],  # 正确参数：seconds/minutes/hours
            id="incremental_sync",
            replace_existing=True
        )

        # 添加「过期清理」测试任务（30秒后执行一次，方便快速验证）
        CacheSyncService.scheduler.add_job(
            func=CacheSyncService.clean_expired_data,
            trigger="date",
            run_date=datetime.now() + timedelta(seconds=test_config["clean_delay_seconds"]),
            id="expired_clean_once",
            replace_existing=True
        )

        # 生产用过期清理任务（每天凌晨2点，注释掉，实际使用时启用）
        # CacheSyncService.scheduler.add_job(
        #     func=CacheSyncService.clean_expired_data,
        #     trigger="cron",
        #     hour=prod_config["clean_hour"],
        #     minute=prod_config["clean_minute"],
        #     id="expired_clean",
        #     replace_existing=True
        # )

        # 打印启动信息
        print("=" * 60)
        print("缓存定时同步服务（模拟版）已启动 🚀")
        print(f"📅 增量同步频率：每{test_config['incremental_seconds']}秒（测试用）")
        print(f"🗑️  过期清理任务：{test_config['clean_delay_seconds']}秒后执行（测试用）")
        print("💡 按 Ctrl+C 可随时停止服务")
        print("=" * 60 + "\n")

        # 启动调度器
        CacheSyncService.scheduler.start()

        # 主线程阻塞（优化退出逻辑，快速响应Ctrl+C）
        try:
            while not CacheSyncService.shutdown_event.is_set():
                time.sleep(0.1)  # 极短睡眠，确保快速响应退出信号
        except KeyboardInterrupt:
            # 额外捕获KeyboardInterrupt，确保万无一失
            CacheSyncService.shutdown_event.set()
        finally:
            # 安全停止调度器
            if CacheSyncService.scheduler:
                CacheSyncService.scheduler.shutdown(wait=False)  # 不等待，快速退出
            print("\n✅ 缓存定时同步服务已安全停止 ✨")
            print("=" * 60)

# 单独运行时启动同步服务
if __name__ == "__main__":
    CacheSyncService.start_scheduled_sync()