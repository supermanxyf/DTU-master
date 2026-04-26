"""
Modbus RTU协议解析工具
提供数据帧编码/解码功能
"""

import struct
import time
from typing import List, Tuple, Optional, Union
from enum import IntEnum


class FunctionCode(IntEnum):
    """Modbus功能码枚举"""
    READ_COILS = 0x01
    READ_DISCRETE_INPUTS = 0x02
    READ_HOLDING_REGISTERS = 0x03
    READ_INPUT_REGISTERS = 0x04
    WRITE_SINGLE_COIL = 0x05
    WRITE_SINGLE_REGISTER = 0x06
    WRITE_MULTIPLE_COILS = 0x0F
    WRITE_MULTIPLE_REGISTERS = 0x10


class ExceptionCode(IntEnum):
    """Modbus异常码枚举"""
    ILLEGAL_FUNCTION = 0x01
    ILLEGAL_DATA_ADDRESS = 0x02
    ILLEGAL_DATA_VALUE = 0x03
    SLAVE_DEVICE_FAILURE = 0x04
    ACKNOWLEDGE = 0x05
    SLAVE_DEVICE_BUSY = 0x06


class ModbusRTU:
    """Modbus RTU协议解析工具"""
    
    def __init__(self):
        """初始化Modbus RTU解析器"""
        pass
    
    def crc16_modbus(self, data: bytes) -> int:
        """
        计算CRC-16/MODBUS校验值
        
        Args:
            data: 要计算CRC的数据
            
        Returns:
            CRC校验值（16位）
        """
        crc = 0xFFFF
        for byte in data:
            crc ^= byte
            for _ in range(8):
                if crc & 0x0001:
                    crc = (crc >> 1) ^ 0xA001
                else:
                    crc >>= 1
        return crc
    
    def add_crc(self, data: bytes) -> bytes:
        """
        为数据添加CRC校验
        
        Args:
            data: 原始数据
            
        Returns:
            添加CRC校验后的数据
        """
        crc = self.crc16_modbus(data)
        return data + bytes([crc & 0xFF, (crc >> 8) & 0xFF])  # 低字节在前
    
    def verify_crc(self, frame: bytes) -> bool:
        """
        验证CRC校验
        
        Args:
            frame: 包含CRC的完整帧
            
        Returns:
            校验是否通过
        """
        if len(frame) < 3:  # 至少需要地址+功能码+CRC
            return False
        
        data = frame[:-2]
        received_crc = frame[-2] | (frame[-1] << 8)  # 低字节在前
        calculated_crc = self.crc16_modbus(data)
        return received_crc == calculated_crc
    
    def int_to_bytes(self, value: int, byte_order: str = 'big') -> bytes:
        """
        将整数转换为字节序列
        
        Args:
            value: 整数值
            byte_order: 字节序 ('big' 或 'little')
            
        Returns:
            字节序列
        """
        return struct.pack(f'>{byte_order[0]}H', value)
    
    def bytes_to_int(self, data: bytes, byte_order: str = 'big') -> int:
        """
        将字节序列转换为整数
        
        Args:
            data: 字节序列
            byte_order: 字节序 ('big' 或 'little')
            
        Returns:
            整数值
        """
        return struct.unpack(f'>{byte_order[0]}H', data)[0]
    
    # ==================== 编码函数 ====================
    
    def encode_read_coils(self, slave_id: int, start_address: int, count: int) -> bytes:
        """
        编码读取线圈状态请求
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            count: 线圈数量
            
        Returns:
            编码后的请求帧
        """
        if not (1 <= count <= 2000):
            raise ValueError("线圈数量必须在1-2000之间")
        
        data = bytes([
            slave_id,
            FunctionCode.READ_COILS,
            (start_address >> 8) & 0xFF,
            start_address & 0xFF,
            (count >> 8) & 0xFF,
            count & 0xFF
        ])
        return self.add_crc(data)
    
    def encode_read_discrete_inputs(self, slave_id: int, start_address: int, count: int) -> bytes:
        """
        编码读取离散输入状态请求
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            count: 输入数量
            
        Returns:
            编码后的请求帧
        """
        if not (1 <= count <= 2000):
            raise ValueError("输入数量必须在1-2000之间")
        
        data = bytes([
            slave_id,
            FunctionCode.READ_DISCRETE_INPUTS,
            (start_address >> 8) & 0xFF,
            start_address & 0xFF,
            (count >> 8) & 0xFF,
            count & 0xFF
        ])
        return self.add_crc(data)
    
    def encode_read_holding_registers(self, slave_id: int, start_address: int, count: int) -> bytes:
        """
        编码读取保持寄存器请求
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            count: 寄存器数量
            
        Returns:
            编码后的请求帧
        """
        if not (1 <= count <= 125):
            raise ValueError("寄存器数量必须在1-125之间")
        
        data = bytes([
            slave_id,
            FunctionCode.READ_HOLDING_REGISTERS,
            (start_address >> 8) & 0xFF,
            start_address & 0xFF,
            (count >> 8) & 0xFF,
            count & 0xFF
        ])
        return self.add_crc(data)
    
    def encode_read_input_registers(self, slave_id: int, start_address: int, count: int) -> bytes:
        """
        编码读取输入寄存器请求
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            count: 寄存器数量
            
        Returns:
            编码后的请求帧
        """
        if not (1 <= count <= 125):
            raise ValueError("寄存器数量必须在1-125之间")
        
        data = bytes([
            slave_id,
            FunctionCode.READ_INPUT_REGISTERS,
            (start_address >> 8) & 0xFF,
            start_address & 0xFF,
            (count >> 8) & 0xFF,
            count & 0xFF
        ])
        return self.add_crc(data)
    
    def encode_write_single_coil(self, slave_id: int, address: int, value: bool) -> bytes:
        """
        编码写单个线圈请求
        
        Args:
            slave_id: 从设备地址
            address: 线圈地址
            value: 线圈值（True=ON, False=OFF）
            
        Returns:
            编码后的请求帧
        """
        coil_value = 0xFF00 if value else 0x0000
        
        data = bytes([
            slave_id,
            FunctionCode.WRITE_SINGLE_COIL,
            (address >> 8) & 0xFF,
            address & 0xFF,
            (coil_value >> 8) & 0xFF,
            coil_value & 0xFF
        ])
        return self.add_crc(data)
    
    def encode_write_single_register(self, slave_id: int, address: int, value: int) -> bytes:
        """
        编码写单个寄存器请求
        
        Args:
            slave_id: 从设备地址
            address: 寄存器地址
            value: 寄存器值（16位）
            
        Returns:
            编码后的请求帧
        """
        if not (0 <= value <= 0xFFFF):
            raise ValueError("寄存器值必须在0-65535之间")
        
        data = bytes([
            slave_id,
            FunctionCode.WRITE_SINGLE_REGISTER,
            (address >> 8) & 0xFF,
            address & 0xFF,
            (value >> 8) & 0xFF,
            value & 0xFF
        ])
        return self.add_crc(data)
    
    def encode_write_multiple_coils(self, slave_id: int, start_address: int, values: List[bool]) -> bytes:
        """
        编码写多个线圈请求
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            values: 线圈值列表
            
        Returns:
            编码后的请求帧
        """
        if not (1 <= len(values) <= 1968):
            raise ValueError("线圈数量必须在1-1968之间")
        
        # 计算字节数
        byte_count = (len(values) + 7) // 8
        
        # 将布尔值转换为字节
        coil_bytes = bytearray(byte_count)
        for i, value in enumerate(values):
            if value:
                coil_bytes[i // 8] |= (1 << (i % 8))
        
        data = bytes([
            slave_id,
            FunctionCode.WRITE_MULTIPLE_COILS,
            (start_address >> 8) & 0xFF,
            start_address & 0xFF,
            (len(values) >> 8) & 0xFF,
            len(values) & 0xFF,
            byte_count
        ]) + bytes(coil_bytes)
        
        return self.add_crc(data)
    
    def encode_write_multiple_registers(self, slave_id: int, start_address: int, values: List[int]) -> bytes:
        """
        编码写多个寄存器请求
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            values: 寄存器值列表
            
        Returns:
            编码后的请求帧
        """
        if not (1 <= len(values) <= 123):
            raise ValueError("寄存器数量必须在1-123之间")
        
        # 检查值范围
        for value in values:
            if not (0 <= value <= 0xFFFF):
                raise ValueError("寄存器值必须在0-65535之间")
        
        byte_count = len(values) * 2
        
        # 将寄存器值转换为字节
        register_bytes = bytearray()
        for value in values:
            register_bytes.extend([
                (value >> 8) & 0xFF,
                value & 0xFF
            ])
        
        data = bytes([
            slave_id,
            FunctionCode.WRITE_MULTIPLE_REGISTERS,
            (start_address >> 8) & 0xFF,
            start_address & 0xFF,
            (len(values) >> 8) & 0xFF,
            len(values) & 0xFF,
            byte_count
        ]) + bytes(register_bytes)
        
        return self.add_crc(data)
    
    # ==================== 解码函数 ====================
    
    def decode_response(self, frame: bytes) -> dict:
        """
        解码Modbus响应帧
        
        Args:
            frame: 响应帧数据
            
        Returns:
            解码后的数据字典
        """
        if not self.verify_crc(frame):
            raise ValueError("CRC校验失败")
        
        if len(frame) < 4:  # 至少需要地址+功能码+CRC
            raise ValueError("响应帧长度不足")
        
        slave_id = frame[0]
        function_code = frame[1]
        
        # 检查是否为异常响应
        if function_code & 0x80:
            if len(frame) < 5:
                raise ValueError("异常响应帧长度不足")
            exception_code = frame[2]
            return {
                'slave_id': slave_id,
                'function_code': function_code & 0x7F,
                'is_exception': True,
                'exception_code': exception_code,
                'exception_message': self.get_exception_message(exception_code)
            }
        
        # 正常响应解码
        if function_code == FunctionCode.READ_COILS:
            return self._decode_read_coils_response(frame)
        elif function_code == FunctionCode.READ_DISCRETE_INPUTS:
            return self._decode_read_discrete_inputs_response(frame)
        elif function_code == FunctionCode.READ_HOLDING_REGISTERS:
            return self._decode_read_holding_registers_response(frame)
        elif function_code == FunctionCode.READ_INPUT_REGISTERS:
            return self._decode_read_input_registers_response(frame)
        elif function_code == FunctionCode.WRITE_SINGLE_COIL:
            return self._decode_write_single_coil_response(frame)
        elif function_code == FunctionCode.WRITE_SINGLE_REGISTER:
            return self._decode_write_single_register_response(frame)
        elif function_code == FunctionCode.WRITE_MULTIPLE_COILS:
            return self._decode_write_multiple_coils_response(frame)
        elif function_code == FunctionCode.WRITE_MULTIPLE_REGISTERS:
            return self._decode_write_multiple_registers_response(frame)
        else:
            raise ValueError(f"不支持的功能码: 0x{function_code:02X}")
    
    def _decode_read_coils_response(self, frame: bytes) -> dict:
        """解码读取线圈响应"""
        byte_count = frame[2]
        data = frame[3:3+byte_count]
        
        # 将字节转换为布尔值列表
        coils = []
        for i in range(byte_count):
            for bit in range(8):
                coils.append(bool(data[i] & (1 << bit)))
        
        return {
            'slave_id': frame[0],
            'function_code': frame[1],
            'is_exception': False,
            'byte_count': byte_count,
            'coils': coils
        }
    
    def _decode_read_discrete_inputs_response(self, frame: bytes) -> dict:
        """解码读取离散输入响应"""
        return self._decode_read_coils_response(frame)
    
    def _decode_read_holding_registers_response(self, frame: bytes) -> dict:
        """解码读取保持寄存器响应"""
        byte_count = frame[2]
        data = frame[3:3+byte_count]
        
        # 将字节转换为寄存器值列表
        registers = []
        for i in range(0, byte_count, 2):
            value = (data[i] << 8) | data[i+1]
            registers.append(value)
        
        return {
            'slave_id': frame[0],
            'function_code': frame[1],
            'is_exception': False,
            'byte_count': byte_count,
            'registers': registers
        }
    
    def _decode_read_input_registers_response(self, frame: bytes) -> dict:
        """解码读取输入寄存器响应"""
        return self._decode_read_holding_registers_response(frame)
    
    def _decode_write_single_coil_response(self, frame: bytes) -> dict:
        """解码写单个线圈响应"""
        address = (frame[2] << 8) | frame[3]
        value = (frame[4] << 8) | frame[5]
        coil_value = value == 0xFF00
        
        return {
            'slave_id': frame[0],
            'function_code': frame[1],
            'is_exception': False,
            'address': address,
            'value': coil_value
        }
    
    def _decode_write_single_register_response(self, frame: bytes) -> dict:
        """解码写单个寄存器响应"""
        address = (frame[2] << 8) | frame[3]
        value = (frame[4] << 8) | frame[5]
        
        return {
            'slave_id': frame[0],
            'function_code': frame[1],
            'is_exception': False,
            'address': address,
            'value': value
        }
    
    def _decode_write_multiple_coils_response(self, frame: bytes) -> dict:
        """解码写多个线圈响应"""
        start_address = (frame[2] << 8) | frame[3]
        count = (frame[4] << 8) | frame[5]
        
        return {
            'slave_id': frame[0],
            'function_code': frame[1],
            'is_exception': False,
            'start_address': start_address,
            'count': count
        }
    
    def _decode_write_multiple_registers_response(self, frame: bytes) -> dict:
        """解码写多个寄存器响应"""
        start_address = (frame[2] << 8) | frame[3]
        count = (frame[4] << 8) | frame[5]
        
        return {
            'slave_id': frame[0],
            'function_code': frame[1],
            'is_exception': False,
            'start_address': start_address,
            'count': count
        }
    
    def get_exception_message(self, exception_code: int) -> str:
        """
        获取异常码对应的错误信息
        
        Args:
            exception_code: 异常码
            
        Returns:
            错误信息
        """
        messages = {
            ExceptionCode.ILLEGAL_FUNCTION: "非法功能码",
            ExceptionCode.ILLEGAL_DATA_ADDRESS: "非法数据地址",
            ExceptionCode.ILLEGAL_DATA_VALUE: "非法数据值",
            ExceptionCode.SLAVE_DEVICE_FAILURE: "从设备故障",
            ExceptionCode.ACKNOWLEDGE: "确认",
            ExceptionCode.SLAVE_DEVICE_BUSY: "从设备忙"
        }
        return messages.get(exception_code, f"未知异常码: 0x{exception_code:02X}")
    
    def format_frame(self, frame: bytes) -> str:
        """
        格式化帧数据为十六进制字符串
        
        Args:
            frame: 帧数据
            
        Returns:
            格式化的十六进制字符串
        """
        return ' '.join([f'{b:02X}' for b in frame])
    
    def parse_frame(self, hex_string: str) -> bytes:
        """
        解析十六进制字符串为字节数据
        
        Args:
            hex_string: 十六进制字符串（空格分隔）
            
        Returns:
            字节数据
        """
        hex_values = hex_string.strip().split()
        return bytes([int(x, 16) for x in hex_values])


# 便捷函数
def create_modbus_rtu() -> ModbusRTU:
    """创建Modbus RTU实例的便捷函数"""
    return ModbusRTU()


if __name__ == "__main__":
    # 测试代码
    modbus = ModbusRTU()
    
    # 测试编码
    print("=== 编码测试 ===")
    
    # 读取保持寄存器
    request = modbus.encode_read_holding_registers(1, 0, 10)
    print(f"读取保持寄存器请求: {modbus.format_frame(request)}")
    
    # 写单个寄存器
    request = modbus.encode_write_single_register(1, 0, 100)
    print(f"写单个寄存器请求: {modbus.format_frame(request)}")
    
    # 测试解码
    print("\n=== 解码测试 ===")
    
    # 模拟响应数据（重新计算正确的CRC）
    response_data = bytes([1, 3, 20, 0, 0, 0, 1, 0, 2, 0, 3, 0, 4, 0, 5, 0, 6, 0, 7, 0, 8, 0, 9, 0, 10])
    response = modbus.add_crc(response_data)
    
    try:
        result = modbus.decode_response(response)
        print(f"解码结果: {result}")
    except Exception as e:
        print(f"解码错误: {e}") 