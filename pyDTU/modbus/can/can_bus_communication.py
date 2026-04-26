"""
CAN总线通信模块：适配智能水表CAN总线数据采集（纯模拟版，无硬件依赖）
"""
import time
from typing import Optional, Dict, List, Tuple


class CANBusClient:
    def __init__(self, device_code: str, can_interface: str = "usbcan", can_config: Optional[Dict] = None):
        """
        初始化CAN总线客户端（纯模拟模式）
        :param device_code: 设备编号
        :param can_interface: CAN接口类型（仅作标识，无实际作用）
        :param can_config: 手动指定CAN配置
        """
        self.device_code = device_code
        self.can_interface = can_interface
        self.is_connected = False  # 模拟连接状态

        # 初始化配置（纯模拟，无需硬件参数）
        if can_config:
            self.can_config = {
                "bitrate": can_config.get("bitrate", 500000),
                "can_id": can_config.get("can_id", 0x123),
                "is_extended_id": can_config.get("is_extended_id", False),
                "timeout": can_config.get("timeout", 0.5)
            }
        else:
            self.can_config = {
                "bitrate": 500000,
                "can_id": 0x123,
                "is_extended_id": False,
                "timeout": 0.5
            }
        print(f"✅ 设备{self.device_code} CAN客户端初始化完成（模拟模式）")

    def connect(self) -> bool:
        """模拟建立CAN总线连接"""
        self.is_connected = True
        print(f"✅ 设备{self.device_code} CAN总线连接成功：{self.can_interface}@{self.can_config['bitrate']}bps（模拟）")
        return True

    def disconnect(self) -> None:
        """模拟关闭CAN总线连接"""
        self.is_connected = False
        print(f"✅ 设备{self.device_code} CAN总线连接已关闭（模拟）")

    def send_can_message(self, data: List[int], can_id: Optional[int] = None, is_extended_id: Optional[bool] = None) -> bool:
        """
        模拟发送CAN消息
        :param data: 消息数据（字节列表，长度≤8）
        :param can_id: CAN节点ID
        :param is_extended_id: 是否扩展帧
        :return: 发送是否成功
        """
        if not self.is_connected:
            print(f"❌ 设备{self.device_code} CAN总线未连接，无法发送消息")
            return False
        if len(data) > 8:
            print(f"❌ CAN消息数据长度超过8字节（当前{len(data)}字节），发送失败")
            return False

        target_can_id = can_id or self.can_config["can_id"]
        target_extended = is_extended_id if is_extended_id is not None else self.can_config["is_extended_id"]

        print(f"📤 设备{self.device_code} 发送CAN消息（模拟）：ID=0x{target_can_id:X}，数据={[hex(d) for d in data]}")
        return True

    def receive_can_message(self, filter_can_id: Optional[int] = None) -> Optional[Dict]:
        """
        模拟接收CAN消息（返回自定义模拟数据）
        :param filter_can_id: 过滤的CAN ID
        :return: 消息字典
        """
        if not self.is_connected:
            print(f"❌ 设备{self.device_code} CAN总线未连接，无法接收消息")
            return None

        # 模拟不同水表的响应数据（可自定义修改）
        simulate_data_map = {
            0x123: [0x00, 0x00, 0x02, 0x58, 0x00, 0x7D, 0x00, 0x00],  # 水表1：600m³，1.25MPa
            0x124: [0x00, 0x00, 0x01, 0x00, 0x00, 0x32, 0x00, 0x00],  # 水表2：256m³，0.5MPa
            0x125: [0x00, 0x00, 0x03, 0xE8, 0x00, 0xC8, 0x00, 0x00]   # 水表3：1000m³，2.0MPa
        }

        # 选择对应ID的模拟数据，默认用配置的ID
        target_id = filter_can_id or self.can_config["can_id"]
        simulate_data = simulate_data_map.get(target_id, [0x00, 0x00, 0x01, 0xF4, 0x00, 0x64, 0x00, 0x00])

        print(f"📥 设备{self.device_code} 接收CAN消息（模拟）：ID=0x{target_id:X}，数据={[hex(d) for d in simulate_data]}")
        return {
            "can_id": target_id,
            "is_extended_id": self.can_config["is_extended_id"],
            "data": simulate_data,
            "timestamp": time.time(),
            "receive_time": time.strftime("%Y-%m-%d %H:%M:%S")
        }

    def read_water_meter_can_data(self, read_cmd: List[int]) -> Optional[Dict]:
        """
        模拟读取CAN总线水表数据
        :param read_cmd: 水表读取指令
        :return: 水表响应数据
        """
        # 1. 模拟发送读取指令
        if not self.send_can_message(data=read_cmd):
            return None

        # 2. 模拟等待响应
        time.sleep(0.5)
        response = self.receive_can_message(filter_can_id=self.can_config["can_id"])
        if not response:
            print(f"⚠️  设备{self.device_code} 未收到CAN水表响应")
            return None

        # 3. 解析水表数据
        response_data = response["data"]
        parsed_data = {}
        if len(response_data) >= 6:
            # 用水量（前4字节大端序，精度0.001m³）
            parsed_data["water_usage"] = (response_data[0] << 24) | (response_data[1] << 16) | (response_data[2] << 8) | response_data[3]
            parsed_data["water_usage"] /= 1000

            # 水压（后2字节大端序，精度0.01MPa）
            parsed_data["water_pressure"] = (response_data[4] << 8) | response_data[5]
            parsed_data["water_pressure"] /= 100

            # 额外模拟数据：电池电压（第7字节，精度0.1V）
            if len(response_data) >= 7:
                parsed_data["battery_voltage"] = response_data[6] / 10.0

        response["parsed_data"] = parsed_data
        print(f"💾 设备{self.device_code} CAN数据已解析（模拟）")
        return response


# 测试代码（直接运行即可，无任何依赖）
if __name__ == "__main__":
    # 测试1：使用默认配置（ID=0x123）
    print("=== 测试1：默认配置水表数据采集 ===")
    can_client1 = CANBusClient(device_code="P001", can_interface="usbcan")
    try:
        if can_client1.connect():
            read_cmd = [0x01, 0x03, 0x00, 0x00, 0x00, 0x02, 0xC4, 0x0B]
            meter_response = can_client1.read_water_meter_can_data(read_cmd)
            if meter_response:
                print(f"\n📊 设备{can_client1.device_code} 水表数据：")
                print(f"原始数据：{meter_response['data']}")
                print(f"解析结果：")
                print(f"  - 用水量：{meter_response['parsed_data']['water_usage']} m³")
                print(f"  - 水压：{meter_response['parsed_data']['water_pressure']} MPa")
    finally:
        can_client1.disconnect()

    # 测试2：自定义CAN ID（0x124）
    print("\n=== 测试2：自定义ID水表数据采集 ===")
    custom_config = {
        "can_id": 0x124,
        "bitrate": 250000
    }
    can_client2 = CANBusClient(device_code="P002", can_config=custom_config)
    try:
        if can_client2.connect():
            read_cmd = [0x01, 0x03, 0x00, 0x00, 0x00, 0x02, 0xC4, 0x0B]
            meter_response = can_client2.read_water_meter_can_data(read_cmd)
            if meter_response:
                print(f"\n📊 设备{can_client2.device_code} 水表数据：")
                print(f"原始数据：{meter_response['data']}")
                print(f"解析结果：")
                print(f"  - 用水量：{meter_response['parsed_data']['water_usage']} m³")
                print(f"  - 水压：{meter_response['parsed_data']['water_pressure']} MPa")
    finally:
        can_client2.disconnect()

    # 测试3：测试超长数据发送（边界条件）
    print("\n=== 测试3：超长数据发送测试 ===")
    can_client3 = CANBusClient(device_code="P003")
    try:
        if can_client3.connect():
            # 发送9字节数据（超过CAN总线8字节限制）
            long_data = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09]
            result = can_client3.send_can_message(data=long_data)
            print(f"超长数据发送结果：{result}")
    finally:
        can_client3.disconnect()