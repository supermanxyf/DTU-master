# Modbus协议模块

本模块提供了Modbus RTU模式的协议规范和解析工具。

## 文件结构

- `protocol_spec.md` - Modbus RTU协议规范文档
- `modbus_rtu.py` - Modbus RTU协议解析工具
- `examples/` - 使用示例
  - `basic_usage.py` - 基本使用示例
  - `serial_communication.py` - 串口通信示例

## 功能特性

- 支持Modbus RTU数据帧格式
- 提供数据帧编码/解码功能
- 支持常用功能码（01-06, 15, 16）
- CRC校验计算
- 串口通信集成

## 快速开始

```python
from modbus.modbus_rtu import ModbusRTU

# 创建Modbus RTU实例
modbus = ModbusRTU()

# 编码读取保持寄存器请求
request = modbus.encode_read_holding_registers(slave_id=1, start_address=0, count=10)

# 解码响应
response_data = modbus.decode_response(response_frame)