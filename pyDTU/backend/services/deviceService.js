const { Device, DeviceConnection, RawData } = require('../models');

class DeviceService {
  // 模拟设备数据采集
  async collectData(deviceCode) {
    try {
      // 查找设备和连接配置
      const device = await Device.findOne({ where: { device_code: deviceCode } });
      const connection = await DeviceConnection.findOne({ where: { device_code: deviceCode } });
      
      if (!device || !connection) {
        throw new Error('设备或连接配置不存在');
      }
      
      // 模拟设备通信，生成随机数据
      // 在实际应用中，这里应该根据协议类型和连接配置与设备进行通信
      let rawValue;
      if (device.device_type === 'WATER') {
        // 模拟水表数据，范围在0-10000之间
        rawValue = (Math.random() * 10000).toFixed(3);
      } else if (device.device_type === 'PRESSURE') {
        // 模拟水压数据，范围在0-1之间
        rawValue = (Math.random()).toFixed(3);
      } else {
        rawValue = (Math.random() * 100).toFixed(3);
      }
      
      // 保存原始数据
      const rawData = await RawData.create({
        device_code: deviceCode,
        raw_value: parseFloat(rawValue),
        collect_time: new Date()
      });
      
      // 更新设备当前读数
      await device.update({
        current_reading: parseFloat(rawValue),
        status: 'ONLINE'
      });
      
      return rawData;
    } catch (error) {
      console.error('采集设备数据失败:', error);
      throw error;
    }
  }
  
  // 批量采集设备数据
  async collectBatchData() {
    try {
      // 获取所有设备
      const devices = await Device.findAll();
      
      const results = [];
      for (const device of devices) {
        try {
          const result = await this.collectData(device.device_code);
          results.push(result);
        } catch (error) {
          console.error(`采集设备 ${device.device_code} 数据失败:`, error);
          // 继续采集其他设备
        }
      }
      
      return results;
    } catch (error) {
      console.error('批量采集设备数据失败:', error);
      throw error;
    }
  }
  
  // 获取设备状态
  async getDeviceStatus(deviceCode) {
    try {
      const device = await Device.findOne({ where: { device_code: deviceCode } });
      if (!device) {
        throw new Error('设备不存在');
      }
      
      return {
        device_code: device.device_code,
        device_name: device.device_name,
        status: device.status,
        current_reading: device.current_reading,
        last_updated: device.updated_at
      };
    } catch (error) {
      console.error('获取设备状态失败:', error);
      throw error;
    }
  }
  
  // 更新设备状态
  async updateDeviceStatus(deviceCode, status) {
    try {
      const device = await Device.findOne({ where: { device_code: deviceCode } });
      if (!device) {
        throw new Error('设备不存在');
      }
      
      await device.update({ status });
      
      return device;
    } catch (error) {
      console.error('更新设备状态失败:', error);
      throw error;
    }
  }
}

module.exports = new DeviceService();