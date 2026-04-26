#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modbus RTU基本使用示例
如何使用ModbusRTU类进行编码和解码
"""

import sys
import os


current_dir = os.path.dirname(os.path.abspath(__file__))
modbus_dir = os.path.join(current_dir, '..')
sys.path.append(modbus_dir)

try:
    from modbus_rtu import ModbusRTU, FunctionCode
except ImportError as e:
    print(f"导入失败: {e}")
    print("请确认 modbus_rtu.py 是否存在于上级目录中。")
    sys.exit(1)




def main():
    """主函数"""
    print("=== Modbus RTU 基本使用示例 ===\n")
    
    # 创建Modbus RTU实例
    modbus = ModbusRTU()
    
    # 示例1：读取保持寄存器
    print("1. 读取保持寄存器示例")
    print("-" * 40)
    
    # 编码请求：从设备1读取地址0开始的10个保持寄存器
    request = modbus.encode_read_holding_registers(slave_id=1, start_address=0, count=10)
    print(f"请求帧: {modbus.format_frame(request)}")
    
    # 模拟响应数据（10个寄存器的值：0, 1, 2, 3, 4, 5, 6, 7, 8, 9）
    response_data = bytes([1, 3, 20, 0, 0, 0, 1, 0, 2, 0, 3, 0, 4, 0, 5, 0, 6, 0, 7, 0, 8, 0, 9, 0, 10])
    response = modbus.add_crc(response_data)
    print(f"响应帧: {modbus.format_frame(response)}")
    
    # 解码响应
    result = modbus.decode_response(response)
    print(f"解码结果: {result}")
    print(f"寄存器值: {result['registers']}")
    print()
    
    # 示例2：写单个寄存器
    print("2. 写单个寄存器示例")
    print("-" * 40)
    
    # 编码请求：向设备1的地址0写入值100
    request = modbus.encode_write_single_register(slave_id=1, address=0, value=100)
    print(f"请求帧: {modbus.format_frame(request)}")
    
    # 模拟响应数据（回显请求内容）
    response_data = bytes([1, 6, 0, 0, 0, 100])
    response = modbus.add_crc(response_data)
    print(f"响应帧: {modbus.format_frame(response)}")
    
    # 解码响应
    result = modbus.decode_response(response)
    print(f"解码结果: {result}")
    print(f"写入地址: {result['address']}, 写入值: {result['value']}")
    print()
    
    # 示例3：写单个线圈
    print("3. 写单个线圈示例")
    print("-" * 40)
    
    # 编码请求：向设备1的地址0写入线圈ON
    request = modbus.encode_write_single_coil(slave_id=1, address=0, value=True)
    print(f"请求帧: {modbus.format_frame(request)}")
    
    # 模拟响应数据
    response_data = bytes([1, 5, 0, 0, 0xFF, 0])
    response = modbus.add_crc(response_data)
    print(f"响应帧: {modbus.format_frame(response)}")
    
    # 解码响应
    result = modbus.decode_response(response)
    print(f"解码结果: {result}")
    print(f"线圈地址: {result['address']}, 线圈状态: {'ON' if result['value'] else 'OFF'}")
    print()
    
    # 示例4：写多个寄存器
    print("4. 写多个寄存器示例")
    print("-" * 40)
    
    # 编码请求：向设备1的地址0开始写入多个寄存器值
    values = [100, 200, 300, 400, 500]
    request = modbus.encode_write_multiple_registers(slave_id=1, start_address=0, values=values)
    print(f"请求帧: {modbus.format_frame(request)}")
    
    # 模拟响应数据
    response_data = bytes([1, 16, 0, 0, 0, 5])
    response = modbus.add_crc(response_data)
    print(f"响应帧: {modbus.format_frame(response)}")
    
    # 解码响应
    result = modbus.decode_response(response)
    print(f"解码结果: {result}")
    print(f"起始地址: {result['start_address']}, 写入数量: {result['count']}")
    print()
    
    # 示例5：异常响应处理
    print("5. 异常响应处理示例")
    print("-" * 40)
    
    # 模拟异常响应（非法功能码）
    exception_data = bytes([1, 0x83, 1])
    exception_response = modbus.add_crc(exception_data)
    print(f"异常响应帧: {modbus.format_frame(exception_response)}")
    
    # 解码异常响应
    result = modbus.decode_response(exception_response)
    print(f"异常解码结果: {result}")
    print(f"异常信息: {result['exception_message']}")
    print()
    
    # 示例6：CRC校验测试
    print("6. CRC校验测试")
    print("-" * 40)
    
    # 测试CRC计算
    test_data = b'\x01\x03\x00\x00\x00\x0A'
    crc = modbus.crc16_modbus(test_data)
    print(f"测试数据: {modbus.format_frame(test_data)}")
    print(f"计算CRC: 0x{crc:04X}")
    
    # 测试CRC验证
    frame_with_crc = test_data + bytes([crc & 0xFF, (crc >> 8) & 0xFF])
    is_valid = modbus.verify_crc(frame_with_crc)
    print(f"添加CRC后: {modbus.format_frame(frame_with_crc)}")
    print(f"CRC验证结果: {'通过' if is_valid else '失败'}")


if __name__ == "__main__":
    main() 