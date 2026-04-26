"""
RS232总线通信测试脚本：验证232与水表的通信稳定性
"""
import time
from modbus.serial.rs232_communication import RS232SerialClient
from modbus.modbus_rtu import FunctionCode


def test_rs232_water_meter_communication(device_code: str, test_duration: int = 5):
    """
    测试RS232与水表的持续通信
    :param device_code: 设备编号
    :param test_duration: 测试时长（分钟）
    """
    print(f"=== 开始RS232水表通信测试（设备：{device_code}，时长：{test_duration}分钟）===")
    rs232_client = RS232SerialClient(device_code=device_code)
    test_end_time = time.time() + test_duration * 60
    success_count = 0
    total_count = 0

    try:
        if not rs232_client.connect():
            print("测试终止：RS232连接初始化失败")
            return

        # 循环测试（每10秒读取一次数据）
        while time.time() < test_end_time:
            total_count += 1
            current_time = time.strftime("%H:%M:%S")
            print(f"\n【{current_time}】第{total_count}次测试：")

            # 读取水表核心数据（寄存器0：当前读数，1：累计用量）
            response = rs232_client.send_modbus_request(
                function_code=FunctionCode.READ_HOLDING_REGISTERS,
                start_addr=0,
                count=2
            )

            if response and not response.get("is_exception"):
                success_count += 1
                current_reading = response["registers"][0]
                cumulative_usage = response["registers"][1]
                print(f"✅ 读取成功：当前读数={current_reading}m³，累计用量={cumulative_usage}m³")
            else:
                print(f"❌ 读取失败：{response.get('exception_message', '未知错误') if response else '无响应'}")

            # 等待10秒后下一次测试
            time.sleep(10)

    except KeyboardInterrupt:
        print("\n=== 测试被手动中断 ===")
    finally:
        # 关闭连接并输出测试报告
        rs232_client.disconnect()
        success_rate = (success_count / total_count) * 100 if total_count > 0 else 0
        print(f"\n=== 测试报告 ===")
        print(f"总测试次数：{total_count}")
        print(f"成功次数：{success_count}")
        print(f"通信成功率：{success_rate:.2f}%")
        print(f"建议：成功率<95%时检查串口线接触、设备供电或通信参数")


# 执行测试（示例设备：W001，测试5分钟）
if __name__ == "__main__":
    test_rs232_water_meter_communication(device_code="W001", test_duration=5)