"""项目入口：演示缓存操作流程（设备信息、连接配置、原始数据）"""
from datetime import datetime, timedelta
from modbus.cache.device_info_cache import DeviceInfoCache
from modbus.cache.device_conn_cache import DeviceConnCache
from modbus.cache.raw_data_cache import RawDataCache
from modbus.sync.cache_sync import CacheSyncService

def demo_cache_workflow():
    """演示缓存操作完整流程"""
    # 1. 初始化：批量同步在线设备信息和连接配置
    print("="*50)
    print("1. 初始化缓存：批量同步在线设备信息")
    DeviceInfoCache.batch_sync_online_devices()
    print("初始化缓存：批量同步设备连接配置")
    DeviceConnCache.batch_sync_all_conn_config()

    # 2. 示例1：获取设备W001的基础信息（从缓存读取）
    print("\n" + "="*50)
    print("2. 示例1：获取设备W001的基础信息")
    w001_info = DeviceInfoCache.get_device_info_from_cache("W001")
    if w001_info:
        print(f"设备W001名称：{w001_info['device_name']}")
        print(f"设备W001状态：{w001_info['status']}")
        print(f"设备W001当前读数：{w001_info['current_reading']} m³")

    # 3. 示例2：获取设备W001的Modbus连接配置（供RTU客户端使用）
    print("\n" + "="*50)
    print("3. 示例2：获取设备W001的Modbus连接配置")
    w001_conn = DeviceConnCache.get_device_conn_from_cache("W001")
    if w001_conn:
        print(f"Modbus协议类型：{w001_conn['protocol_type']}")
        print(f"波特率：{w001_conn['baud_rate']}")
        print(f"数据位/停止位/校验位：{w001_conn['data_bits']}/{w001_conn['stop_bits']}/{w001_conn['parity']}")
        print(f"IP地址/端口：{w001_conn['ip_address']}:{w001_conn['port']}")

    # 4. 示例3：同步设备W001的原始数据到缓存，并获取最新5条
    print("\n" + "="*50)
    print("4. 示例3：同步并获取设备W001的最新5条原始数据")
    RawDataCache.sync_raw_data_to_cache(
        device_code="W001",
        start_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        end_time=(datetime.now() - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
    )
    w001_raw_data = RawDataCache.get_raw_data_from_cache("W001", limit=5)
    if w001_raw_data:
        for idx, data in enumerate(w001_raw_data, 1):
            print(f"第{idx}条：采集时间={data['collect_time']}，原始值={data['raw_value']}")

    # 5. 示例4：模拟Modbus采集新数据，添加到缓存
    print("\n" + "="*50)
    print("5. 示例4：模拟Modbus采集新数据并添加到缓存")
    new_raw_data = {
        "device_code": "W001",
        "raw_value": 1235.678,
        "collect_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    if RawDataCache.add_new_raw_data_to_cache(new_raw_data):
        print(f"新数据添加成功：{new_raw_data}")
        latest_data = RawDataCache.get_raw_data_from_cache("W001", limit=1)
        print(f"验证最新数据：{latest_data[0]['collect_time']} - {latest_data[0]['raw_value']}")

    print("\n" + "="*50)
    print("缓存操作演示完成！")

if __name__ == "__main__":
    # 方式1：运行缓存操作演示（测试单个功能时使用）
    # demo_cache_workflow()

    # 方式2：启动定时同步服务（生产环境使用，支持Ctrl+C中断）
    CacheSyncService.start_scheduled_sync()