"""
CAN总线通信测试脚本：验证CAN与水表的通信稳定性及数据完整性
"""
import time
from modbus.can.can_bus_communication import CANBusClient


def test_can_water_meter_communication(device_code: str, test_cycles: int = 10):
    """
    测试CAN总线与水表的通信（多次请求-响应）
    :param device_code: 设备编号
    :param test_cycles: 测试循环次数
    """
    print(f"=== 开始CAN水表通信测试（设备：{device_code}，循环次数：{test_cycles}）===")
    can_client = CANBusClient(device_code=device_code, can_interface="usbcan")
    success_count = 0
    # 水表读取指令（需根据实际水表协议调整）
    WATER_METER_READ_CMD = [0x01, 0x03, 0x00, 0x00, 0x00, 0x02, 0xC4, 0x0B]

    try:
        if not can_client.connect():
            print("测试终止：CAN总线连接初始化失败")
            return

        for cycle in range(1, test_cycles + 1):
            current_time = time.strftime("%H:%M:%S")
            print(f"\n【{current_time}】第{cycle}次测试：")

            # 读取水表数据
            response = can_client.read_water_meter_can_data(read_cmd=WATER_METER_READ_CMD)

            if response and response.get("parsed_data"):
                success_count += 1
                usage = response["parsed_data"]["water_usage"]
                pressure = response["parsed_data"]["water_pressure"]
                print(f"✅ 读取成功：用水量={usage}m³，水压={pressure}MPa")
            else:
                print(f"❌ 读取失败：未获取有效数据")

            # 间隔2秒进行下一次测试
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n=== 测试被手动中断 ===")
    finally:
        # 关闭连接并输出报告
        can_client.disconnect()
        success_rate = (success_count / test_cycles) * 100 if test_cycles > 0 else 0
        print(f"\n=== 测试报告 ===")
        print(f"总测试次数：{test_cycles}")
        print(f"成功次数：{success_count}")
        print(f"通信成功率：{success_rate:.2f}%")
        print(f"故障排查：1. 检查CAN总线终端电阻（120Ω）；2. 确认水表CAN ID匹配；3. 测试总线负载率")


# 执行测试（示例设备：P001，测试10次）
if __name__ == "__main__":
    test_can_water_meter_communication(device_code="P001", test_cycles=10)