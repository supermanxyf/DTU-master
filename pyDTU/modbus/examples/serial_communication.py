#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modbus RTU串口通信示例
如何通过串口与Modbus设备通信
"""

import sys
import os
import time
import threading
from typing import Optional


current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)
modbus_rtu_path = os.path.join(parent_dir, "modbus_rtu.py")
if not os.path.exists(modbus_rtu_path):
    raise FileNotFoundError(f"缺少必要的modbus_rtu.py文件，请确认其存在于 {parent_dir}")

try:
    from modbus_rtu import ModbusRTU, FunctionCode
except ImportError as e:
    print(f"导入错误: {e}")
    raise


class ModbusSerialClient:
    """Modbus串口客户端"""
    
    def __init__(self, port: str = '/dev/ttyUSB0', baudrate: int = 9600, 
                 timeout: float = 1.0, retries: int = 3):
        """
        初始化Modbus串口客户端
        
        Args:
            port: 串口设备名
            baudrate: 波特率
            timeout: 超时时间（秒）
            retries: 重试次数
        """
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.retries = retries
        self.modbus = ModbusRTU()
        self.serial = None
        
        # 尝试导入pyserial
        try:
            import serial
            self.serial_module = serial
        except ImportError:
            print("警告: 未安装pyserial模块，将使用模拟模式")
            print("安装命令: pip install pyserial")
            self.serial_module = None
    
    def connect(self) -> bool:
        """
        连接串口设备
        
        Returns:
            连接是否成功
        """
        if self.serial_module is None:
            print("模拟模式：串口连接成功")
            return True
        
        try:
            self.serial = self.serial_module.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=self.serial_module.EIGHTBITS,
                parity=self.serial_module.PARITY_NONE,
                stopbits=self.serial_module.STOPBITS_ONE,
                timeout=self.timeout
            )
            print(f"串口连接成功: {self.port} @ {self.baudrate}bps")
            return True
        except Exception as e:
            print(f"串口连接失败: {e}")
            print("切换到模拟模式")
            self.serial_module = None
            return True
    
    def disconnect(self):
        """断开串口连接"""
        if self.serial and self.serial.is_open:
            self.serial.close()
            print("串口连接已断开")
    
    def send_frame(self, frame: bytes) -> bool:
        """
        发送Modbus帧
        
        Args:
            frame: 要发送的帧数据
            
        Returns:
            发送是否成功
        """
        if self.serial_module is None:
            print(f"模拟发送: {self.modbus.format_frame(frame)}")
            return True
        
        try:
            if self.serial and self.serial.is_open:
                self.serial.write(frame)
                return True
            else:
                print("串口未连接")
                return False
        except Exception as e:
            print(f"发送失败: {e}")
            return False
    
    def receive_frame(self) -> Optional[bytes]:
        """
        接收Modbus帧
        
        Returns:
            接收到的帧数据，失败返回None
        """
        if self.serial_module is None:
            # 模拟接收响应
            return self._simulate_response()
        
        try:
            if not (self.serial and self.serial.is_open):
                print("串口未连接")
                return None
            
            # 等待数据
            if self.serial.in_waiting == 0:
                time.sleep(0.1)
                if self.serial.in_waiting == 0:
                    print("接收超时")
                    return None
            
            # 读取数据
            data = self.serial.read(self.serial.in_waiting)
            if data:
                print(f"模拟接收: {self.modbus.format_frame(data)}")
                return data
            else:
                print("未接收到数据")
                return None
                
        except Exception as e:
            print(f"接收失败: {e}")
            return None
    
    def _simulate_response(self) -> bytes:
        """模拟响应数据"""
        # 这里可以根据实际需要返回不同的模拟响应
        import random
        
        # 模拟读取保持寄存器的响应
        slave_id = 1
        function_code = FunctionCode.READ_HOLDING_REGISTERS
        byte_count = 10  # 5个寄存器 * 2字节
        registers = [random.randint(0, 65535) for _ in range(5)]
        
        # 构建响应数据
        response_data = bytes([slave_id, function_code, byte_count])
        for reg in registers:
            response_data += bytes([(reg >> 8) & 0xFF, reg & 0xFF])
        
        # 添加CRC
        response = self.modbus.add_crc(response_data)
        return response
    
    def read_holding_registers(self, slave_id: int, start_address: int, 
                              count: int) -> Optional[dict]:
        """
        读取保持寄存器
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            count: 寄存器数量
            
        Returns:
            解码后的响应数据，失败返回None
        """
        # 编码请求
        request = self.modbus.encode_read_holding_registers(slave_id, start_address, count)
        print(f"发送请求: {self.modbus.format_frame(request)}")
        
        # 发送请求
        if not self.send_frame(request):
            return None
        
        # 接收响应
        response = self.receive_frame()
        if response is None:
            return None
        
        # 解码响应
        try:
            result = self.modbus.decode_response(response)
            return result
        except Exception as e:
            print(f"解码失败: {e}")
            return None
    
    def write_single_register(self, slave_id: int, address: int, 
                             value: int) -> Optional[dict]:
        """
        写单个寄存器
        
        Args:
            slave_id: 从设备地址
            address: 寄存器地址
            value: 寄存器值
            
        Returns:
            解码后的响应数据，失败返回None
        """
        # 编码请求
        request = self.modbus.encode_write_single_register(slave_id, address, value)
        print(f"发送请求: {self.modbus.format_frame(request)}")
        
        # 发送请求
        if not self.send_frame(request):
            return None
        
        # 接收响应
        response = self.receive_frame()
        if response is None:
            return None
        
        # 解码响应
        try:
            result = self.modbus.decode_response(response)
            return result
        except Exception as e:
            print(f"解码失败: {e}")
            return None
    
    def continuous_monitoring(self, slave_id: int, start_address: int, 
                             count: int, interval: float = 1.0):
        """
        连续监控寄存器值
        
        Args:
            slave_id: 从设备地址
            start_address: 起始地址
            count: 寄存器数量
            interval: 监控间隔（秒）
        """
        print(f"开始连续监控: 设备{slave_id}, 地址{start_address}-{start_address+count-1}")
        print("按Ctrl+C停止监控\n")
        
        try:
            while True:
                result = self.read_holding_registers(slave_id, start_address, count)
                if result and not result.get('is_exception', False):
                    print(f"时间: {time.strftime('%H:%M:%S')}")
                    print(f"寄存器值: {result.get('registers', [])}")
                    print("-" * 30)
                else:
                    print(f"读取失败: {result}")
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n监控已停止")


def main():
    """主函数"""
    print("=== Modbus RTU 串口通信示例 ===\n")
    
    # 创建Modbus串口客户端
    # 注意：请根据实际情况修改串口参数
    client = ModbusSerialClient(
        port='/dev/ttyUSB0',  # 串口设备名
        baudrate=9600,        # 波特率
        timeout=1.0,          # 超时时间
        retries=3             # 重试次数
    )
    
    # 连接串口
    if not client.connect():
        print("无法连接串口，程序退出")
        return
    
    try:
        # 示例1：读取保持寄存器
        print("1. 读取保持寄存器")
        print("-" * 40)
        result = client.read_holding_registers(slave_id=1, start_address=0, count=5)
        if result:
            print(f"读取成功: {result}")
            if 'registers' in result:
                print(f"寄存器值: {result['registers']}")
        print()
        
        # 示例2：写单个寄存器
        print("2. 写单个寄存器")
        print("-" * 40)
        result = client.write_single_register(slave_id=1, address=0, value=12345)
        if result:
            print(f"写入成功: {result}")
        print()
        
        # 示例3：连续监控（可选）
        print("3. 连续监控（5秒后开始，按Ctrl+C停止）")
        print("-" * 40)
        time.sleep(5)
        client.continuous_monitoring(slave_id=1, start_address=0, count=3, interval=2.0)
        
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    finally:
        # 断开连接
        client.disconnect()


if __name__ == "__main__":
    main() 