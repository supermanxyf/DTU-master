#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    Modbus RTU综合测试脚本
    测试所有功能是否正常工作
"""

import sys
import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modbus.modbus_rtu import ModbusRTU, FunctionCode, ExceptionCode


def test_crc_calculation():
    """测试CRC计算"""
    print("测试CRC计算...")
    modbus = ModbusRTU()
    
    # 测试数据
    test_cases = [
        (b'\x01\x03\x00\x00\x00\x0A', 0xCDC5),
        (b'\x01\x06\x00\x00\x00\x64', 0x2188),  # 修正字节序
        (b'\x01\x05\x00\x00\xFF\x00', 0x3A8C),  # 修正字节序
    ]
    
    for data, expected_crc in test_cases:
        calculated_crc = modbus.crc16_modbus(data)
        status = "✓" if calculated_crc == expected_crc else "✗"
        print(f"  {status} {modbus.format_frame(data)} -> 0x{calculated_crc:04X} (期望: 0x{expected_crc:04X})")
    
    print()


def test_encoding():
    """测试编码功能"""
    print("测试编码功能...")
    modbus = ModbusRTU()
    
    # 测试读取保持寄存器
    request = modbus.encode_read_holding_registers(1, 0, 10)
    print(f"  读取保持寄存器: {modbus.format_frame(request)}")
    
    # 测试写单个寄存器
    request = modbus.encode_write_single_register(1, 0, 100)
    print(f"  写单个寄存器: {modbus.format_frame(request)}")
    
    # 测试写单个线圈
    request = modbus.encode_write_single_coil(1, 0, True)
    print(f"  写单个线圈: {modbus.format_frame(request)}")
    
    # 测试写多个寄存器
    request = modbus.encode_write_multiple_registers(1, 0, [100, 200, 300])
    print(f"  写多个寄存器: {modbus.format_frame(request)}")
    
    print()


def test_decoding():
    """测试解码功能"""
    print("测试解码功能...")
    modbus = ModbusRTU()
    
    # 测试读取保持寄存器响应
    response_data = bytes([1, 3, 6, 0, 100, 0, 200, 0, 44])  # 300 -> 44 (300 % 256)
    response = modbus.add_crc(response_data)
    result = modbus.decode_response(response)
    print(f"  读取保持寄存器响应: {result}")
    
    # 测试写单个寄存器响应
    response_data = bytes([1, 6, 0, 0, 0, 100])
    response = modbus.add_crc(response_data)
    result = modbus.decode_response(response)
    print(f"  写单个寄存器响应: {result}")
    
    # 测试异常响应
    exception_data = bytes([1, 0x83, 2])  # 非法数据地址
    exception_response = modbus.add_crc(exception_data)
    result = modbus.decode_response(exception_response)
    print(f"  异常响应: {result}")
    
    print()


def test_error_handling():
    """测试错误处理"""
    print("测试错误处理...")
    modbus = ModbusRTU()
    
    # 测试无效的CRC
    invalid_frame = b'\x01\x03\x00\x00\x00\x0A\xFF\xFF'
    try:
        result = modbus.decode_response(invalid_frame)
        print(f"  ✗ 应该抛出CRC错误，但得到了: {result}")
    except ValueError as e:
        print(f"  ✓ CRC错误处理正常: {e}")
    
    # 测试参数验证
    try:
        request = modbus.encode_read_holding_registers(1, 0, 200)  # 超过最大数量
        print(f"  ✗ 应该抛出参数错误，但得到了: {modbus.format_frame(request)}")
    except ValueError as e:
        print(f"  ✓ 参数验证正常: {e}")
    
    print()


def test_function_codes():
    """测试功能码枚举"""
    print("测试功能码枚举...")
    
    print(f"  读取线圈: 0x{FunctionCode.READ_COILS:02X}")
    print(f"  读取离散输入: 0x{FunctionCode.READ_DISCRETE_INPUTS:02X}")
    print(f"  读取保持寄存器: 0x{FunctionCode.READ_HOLDING_REGISTERS:02X}")
    print(f"  读取输入寄存器: 0x{FunctionCode.READ_INPUT_REGISTERS:02X}")
    print(f"  写单个线圈: 0x{FunctionCode.WRITE_SINGLE_COIL:02X}")
    print(f"  写单个寄存器: 0x{FunctionCode.WRITE_SINGLE_REGISTER:02X}")
    print(f"  写多个线圈: 0x{FunctionCode.WRITE_MULTIPLE_COILS:02X}")
    print(f"  写多个寄存器: 0x{FunctionCode.WRITE_MULTIPLE_REGISTERS:02X}")
    
    print()


def test_exception_codes():
    """测试异常码枚举"""
    print("测试异常码枚举...")
    
    print(f"  非法功能码: 0x{ExceptionCode.ILLEGAL_FUNCTION:02X}")
    print(f"  非法数据地址: 0x{ExceptionCode.ILLEGAL_DATA_ADDRESS:02X}")
    print(f"  非法数据值: 0x{ExceptionCode.ILLEGAL_DATA_VALUE:02X}")
    print(f"  从设备故障: 0x{ExceptionCode.SLAVE_DEVICE_FAILURE:02X}")
    print(f"  确认: 0x{ExceptionCode.ACKNOWLEDGE:02X}")
    print(f"  从设备忙: 0x{ExceptionCode.SLAVE_DEVICE_BUSY:02X}")
    
    print()


def main():
    """主函数"""
    print("=== Modbus RTU 综合测试 ===\n")
    
    try:
        test_crc_calculation()
        test_encoding()
        test_decoding()
        test_error_handling()
        test_function_codes()
        test_exception_codes()
        
        print("所有测试完成！✓")
        
    except Exception as e:
        print(f"测试失败: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 