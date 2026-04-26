"""
Modbus RTU协议模块
提供Modbus RTU协议的编码/解码功能
"""

from .modbus_rtu import ModbusRTU, FunctionCode, ExceptionCode, create_modbus_rtu

__version__ = "1.0.0"
__author__ = "pyDTU Team"

__all__ = [
    'ModbusRTU',
    'FunctionCode', 
    'ExceptionCode',
    'create_modbus_rtu'
] 