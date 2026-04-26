"""
RS232总线通信模块：适配智能水表数据采集（纯模拟版，无硬件/缓存依赖）
支持Modbus RTU协议，模拟串口通信和数据交互
"""
import time
from enum import Enum
from typing import Optional, Dict, List


# 模拟Modbus功能码枚举（替代原FunctionCode）
class FunctionCode(Enum):
    READ_HOLDING_REGISTERS = 0x03
    READ_INPUT_REGISTERS = 0x04
    WRITE_SINGLE_REGISTER = 0x06
    WRITE_SINGLE_COIL = 0x05


# 模拟Modbus RTU编码解码类（替代原ModbusRTU）
class MockModbusRTU:
    def encode_read_holding_registers(self, slave_id: int, start_addr: int, count: int) -> bytes:
        """模拟编码读取保持寄存器请求"""
        # 构造模拟请求帧（slave_id + 功能码 + 起始地址 + 数量 + CRC）
        return bytes([slave_id, 0x03, (start_addr >> 8) & 0xFF, start_addr & 0xFF, 0x00, count, 0x00, 0x00])

    def encode_read_input_registers(self, slave_id: int, start_addr: int, count: int) -> bytes:
        """模拟编码读取输入寄存器请求"""
        return bytes([slave_id, 0x04, (start_addr >> 8) & 0xFF, start_addr & 0xFF, 0x00, count, 0x00, 0x00])

    def encode_write_single_register(self, slave_id: int, start_addr: int, value: int) -> bytes:
        """模拟编码写单个寄存器请求"""
        return bytes([slave_id, 0x06, (start_addr >> 8) & 0xFF, start_addr & 0xFF, (value >> 8) & 0xFF, value & 0xFF, 0x00, 0x00])

    def encode_write_single_coil(self, slave_id: int, start_addr: int, value: bool) -> bytes:
        """模拟编码写单个线圈请求"""
        val = 0xFF00 if value else 0x0000
        return bytes([slave_id, 0x05, (start_addr >> 8) & 0xFF, start_addr & 0xFF, (val >> 8) & 0xFF, val & 0xFF, 0x00, 0x00])

    def format_frame(self, frame: bytes) -> str:
        """格式化帧数据为16进制字符串"""
        return " ".join([f"0x{b:02X}" for b in frame])

    def decode_response(self, frame: bytes) -> Dict:
        """模拟解码Modbus响应"""
        # 模拟水表寄存器数据（可自定义修改）
        register_data = {
            0: 1250,    # 当前读数 (m³)
            1: 5680,    # 累计用量 (m³)
            2: 125,     # 水压 (0.01MPa → 1.25MPa)
            10: 30      # 采样间隔 (秒)
        }

        # 解析功能码
        func_code = frame[1] if len(frame) > 1 else 0

        if func_code == 0x03:  # 读取保持寄存器响应
            addr = (frame[2] << 8) | frame[3]
            return {
                "slave_id": frame[0],
                "function_code": func_code,
                "registers": [register_data.get(addr, 0)],
                "is_exception": False
            }
        elif func_code == 0x06:  # 写单个寄存器响应
            addr = (frame[2] << 8) | frame[3]
            value = (frame[4] << 8) | frame[5]
            return {
                "slave_id": frame[0],
                "function_code": func_code,
                "address": addr,
                "value": value,
                "is_exception": False
            }
        else:
            return {
                "is_exception": True,
                "exception_code": 0x01,
                "message": "不支持的功能码"
            }


class RS232SerialClient:
    def __init__(self, device_code: str, mock_config: Optional[Dict] = None):
        """
        初始化RS232串口客户端（纯模拟模式）
        :param device_code: 设备编号（如W001、P001）
        :param mock_config: 模拟配置参数（串口号、波特率等）
        """
        self.device_code = device_code
        self.modbus = MockModbusRTU()
        self.is_connected = False  # 模拟连接状态

        # 模拟串口配置（默认值）
        self.conn_config = mock_config or {
            "port": "/dev/ttyUSB0",  # 模拟串口号
            "baud_rate": 9600,
            "data_bits": 8,
            "stop_bits": 1,
            "parity": "N",
            "timeout": 1.0
        }
        print(f"✅ 设备{self.device_code} RS232客户端初始化完成（模拟模式）")

    def connect(self) -> bool:
        """模拟建立RS232串口连接"""
        self.is_connected = True
        print(f"✅ 设备{self.device_code} RS232连接成功：{self.conn_config['port']}@{self.conn_config['baud_rate']}bps")
        return True

    def disconnect(self) -> None:
        """模拟关闭RS232串口连接"""
        self.is_connected = False
        print(f"✅ 设备{self.device_code} RS232连接已关闭")

    def send_modbus_request(self, function_code: FunctionCode, start_addr: int, count: int = 1, values: List[int] = None) -> Optional[Dict]:
        """
        模拟发送Modbus RTU请求并接收响应
        :param function_code: Modbus功能码
        :param start_addr: 起始地址
        :param count: 寄存器数量
        :param values: 写入值列表
        :return: 解码后的响应数据
        """
        if not self.is_connected:
            print(f"❌ 设备{self.device_code} RS232未连接，无法发送请求")
            return None

        # 1. 模拟编码请求帧
        slave_id = 1
        try:
            if function_code == FunctionCode.READ_HOLDING_REGISTERS:
                request_frame = self.modbus.encode_read_holding_registers(slave_id, start_addr, count)
            elif function_code == FunctionCode.READ_INPUT_REGISTERS:
                request_frame = self.modbus.encode_read_input_registers(slave_id, start_addr, count)
            elif function_code == FunctionCode.WRITE_SINGLE_REGISTER:
                if not values or len(values) != 1:
                    raise ValueError("写单个寄存器需传入1个值")
                request_frame = self.modbus.encode_write_single_register(slave_id, start_addr, values[0])
            elif function_code == FunctionCode.WRITE_SINGLE_COIL:
                if not values or len(values) != 1:
                    raise ValueError("写单个线圈需传入1个布尔值")
                request_frame = self.modbus.encode_write_single_coil(slave_id, start_addr, values[0])
            else:
                raise ValueError(f"不支持的功能码：{function_code}")
        except Exception as e:
            print(f"❌ 设备{self.device_code} Modbus请求编码失败：{str(e)}")
            return None

        # 2. 模拟发送请求
        print(f"📤 设备{self.device_code} 发送RS232请求：{self.modbus.format_frame(request_frame)}")
        time.sleep(0.1)

        # 3. 模拟接收响应（直接返回编码后的请求作为响应帧）
        print(f"📥 设备{self.device_code} 接收RS232响应：{self.modbus.format_frame(request_frame)}")

        # 4. 模拟解码响应
        try:
            return self.modbus.decode_response(request_frame)
        except Exception as e:
            print(f"❌ 设备{self.device_code} Modbus响应解码失败：{str(e)}")
            return None

    def batch_read_water_meter_data(self, register_addrs: List[int]) -> Dict:
        """
        模拟批量读取水表核心数据
        :param register_addrs: 寄存器地址列表
        :return: 键值对格式数据
        """
        meter_data = {}
        for addr in register_addrs:
            response = self.send_modbus_request(
                function_code=FunctionCode.READ_HOLDING_REGISTERS,
                start_addr=addr,
                count=1
            )
            if response and not response.get("is_exception"):
                meter_data[addr] = response["registers"][0]
                print(f"✅ 设备{self.device_code} 读取寄存器{addr}成功：{meter_data[addr]}")
                time.sleep(0.05)
            else:
                meter_data[addr] = None
                print(f"⚠️  设备{self.device_code} 读取寄存器{addr}失败")
        return meter_data


# 测试代码（直接运行即可，无任何依赖）
if __name__ == "__main__":
    # 1. 自定义模拟配置（可选）
    mock_config = {
        "port": "/dev/ttyUSB0",
        "baud_rate": 9600,
        "data_bits": 8,
        "stop_bits": 1,
        "parity": "N"
    }

    # 2. 初始化RS232客户端（模拟模式）
    rs232_client = RS232SerialClient(device_code="W001", mock_config=mock_config)

    try:
        # 3. 建立模拟连接
        if rs232_client.connect():
            # 4. 批量读取水表数据
            print("\n=== 批量读取水表数据 ===")
            water_meter_data = rs232_client.batch_read_water_meter_data(register_addrs=[0, 1, 2])
            print(f"\n📊 设备{rs232_client.device_code} 水表数据：")
            print(f"当前读数：{water_meter_data.get(0)} m³")
            print(f"累计用量：{water_meter_data.get(1)} m³")
            print(f"当前水压：{water_meter_data.get(2) / 100:.2f} MPa")

            # 5. 模拟写操作：设置采样间隔
            print("\n=== 写入采样间隔配置 ===")
            write_response = rs232_client.send_modbus_request(
                function_code=FunctionCode.WRITE_SINGLE_REGISTER,
                start_addr=10,
                values=[30]
            )
            if write_response and not write_response.get("is_exception"):
                print(f"✅ 设备{rs232_client.device_code} 采样间隔设置成功：{write_response['value']}秒")
    finally:
        # 6. 关闭模拟连接
        rs232_client.disconnect()