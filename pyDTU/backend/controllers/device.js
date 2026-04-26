const { Op } = require('sequelize');
const { Device, DeviceConnection, RawData } = require('../models');

// 查询设备列表
exports.list = async (req, res) => {
  try {
    console.log('查询设备列表, 参数:', req.query);
    const { page = 1, limit = 10, device_code, device_name, device_type, status } = req.query;
    
    const where = {};
    if (device_code) {
      where.device_code = { [Op.like]: `%${device_code}%` };
    }
    if (device_name) {
      where.device_name = { [Op.like]: `%${device_name}%` };
    }
    if (device_type) {
      where.device_type = device_type;
    }
    if (status) {
      where.status = status;
    }
    
    const { count, rows } = await Device.findAndCountAll({
      where,
      limit: parseInt(limit),
      offset: (parseInt(page) - 1) * parseInt(limit)
    });
    console.log('查询到的设备数量:', count);
    console.log('查询到的设备:', rows.map(r => r.toJSON()));
    
    // 为每个设备查询通信配置
    const devicesWithConnection = await Promise.all(
      rows.map(async (device) => {
        const connection = await DeviceConnection.findOne({ where: { device_code: device.device_code } });
        console.log('设备', device.device_code, '的通信配置:', connection ? connection.toJSON() : '未找到');
        return {
          ...device.toJSON(),
          connection: connection ? connection.toJSON() : null
        };
      })
    );
    console.log('返回的完整设备列表数据:', devicesWithConnection);
    
    res.json({
      code: 200,
      msg: '查询成功',
      data: {
        total: count,
        rows: devicesWithConnection
      }
    });
  } catch (error) {
    console.error('查询设备列表失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 查询设备详情
exports.get = async (req, res) => {
  try {
    const { id } = req.params;
    console.log('查询设备详情, id:', id);
    
    const device = await Device.findByPk(id);
    console.log('查询到的设备信息:', device ? device.toJSON() : '未找到设备');
    
    if (!device) {
      return res.status(404).json({
        code: 404,
        msg: '设备不存在'
      });
    }
    
    // 查询设备通信配置
    const connection = await DeviceConnection.findOne({ where: { device_code: device.device_code } });
    console.log('查询到的设备通信配置:', connection ? connection.toJSON() : '未找到通信配置');
    
    // 合并设备信息和通信配置
    const deviceData = {
      ...device.toJSON(),
      connection: connection ? connection.toJSON() : null
    };
    console.log('返回的完整设备数据:', deviceData);
    
    res.json({
      code: 200,
      msg: '查询成功',
      data: deviceData
    });
  } catch (error) {
    console.error('查询设备详情失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 新增设备
exports.create = async (req, res) => {
  try {
    const { device_code, device_name, device_description, device_type, installation_location, owner_id, created_by } = req.body;
    
    // 检查设备编号是否已存在
    const existingDevice = await Device.findOne({ where: { device_code } });
    if (existingDevice) {
      return res.status(400).json({
        code: 400,
        msg: '设备编号已存在'
      });
    }
    
    // 开始事务
    const transaction = await Device.sequelize.transaction();
    
    try {
      // 创建设备
      const device = await Device.create({
        device_code,
        device_name,
        device_description,
        device_type,
        installation_location,
        owner_id,
        created_by
      }, { transaction });
      
      // 创建设备连接配置
      await DeviceConnection.create({
        device_code,
        baud_rate: 9600,
        data_bits: 8,
        stop_bits: 1,
        parity: 'N',
        protocol_type: 'MODBUS_RTU'
      }, { transaction });
      
      // 提交事务
      await transaction.commit();
      
      res.json({
        code: 200,
        msg: '创建成功',
        data: device
      });
    } catch (error) {
      // 回滚事务
      await transaction.rollback();
      throw error;
    }
  } catch (error) {
    console.error('创建设备失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 修改设备
exports.update = async (req, res) => {
  try {
    const { id } = req.params;
    const { device_name, device_description, device_type, status, installation_location, owner_id, updated_by, current_reading, device_code } = req.body;

    // 查找设备
    const device = await Device.findByPk(id);
    if (!device) {
      return res.status(404).json({
        code: 404,
        msg: '设备不存在'
      });
    }

    // 检查设备编号是否已存在（如果要修改设备编号）
    if (device_code && device_code !== device.device_code) {
      const existingDevice = await Device.findOne({ where: { device_code } });
      if (existingDevice) {
        return res.status(400).json({
          code: 400,
          msg: '设备编号已存在'
        });
      }
    }

    // 开始事务
    const transaction = await Device.sequelize.transaction();

    try {
      // 更新设备信息
      const updateData = {};
      if (device_name !== undefined) updateData.device_name = device_name;
      if (device_description !== undefined) updateData.device_description = device_description;
      if (device_type !== undefined) updateData.device_type = device_type;
      if (status !== undefined) updateData.status = status;
      if (installation_location !== undefined) updateData.installation_location = installation_location;
      if (owner_id !== undefined) updateData.owner_id = owner_id;
      if (updated_by !== undefined) updateData.updated_by = updated_by;
      if (current_reading !== undefined) updateData.current_reading = current_reading;
      if (device_code !== undefined) updateData.device_code = device_code;

      await device.update(updateData, { transaction });

      // 如果设备编号发生变化，更新设备连接配置
      if (device_code && device_code !== device.device_code) {
        const connection = await DeviceConnection.findOne({ where: { device_code: device.device_code } });
        if (connection) {
          await connection.update({ device_code }, { transaction });
        }
      }

      // 提交事务
      await transaction.commit();

      res.json({
        code: 200,
        msg: '更新成功',
        data: device
      });
    } catch (error) {
      // 回滚事务
      await transaction.rollback();
      throw error;
    }
  } catch (error) {
    console.error('更新设备失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 删除设备
exports.delete = async (req, res) => {
  try {
    const { id } = req.params;
    
    // 查找设备
    const device = await Device.findByPk(id);
    if (!device) {
      return res.status(404).json({
        code: 404,
        msg: '设备不存在'
      });
    }
    
    // 开始事务
    const transaction = await Device.sequelize.transaction();
    
    try {
      // 删除设备连接配置
      await DeviceConnection.destroy({ where: { device_code: device.device_code }, transaction });
      
      // 删除设备
      await device.destroy({ transaction });
      
      // 提交事务
      await transaction.commit();
      
      res.json({
        code: 200,
        msg: '删除成功'
      });
    } catch (error) {
      // 回滚事务
      await transaction.rollback();
      throw error;
    }
  } catch (error) {
    console.error('删除设备失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 更新设备连接配置
exports.updateConnection = async (req, res) => {
  try {
    const { device_code } = req.params;
    const { baud_rate, data_bits, stop_bits, parity, protocol_type, ip_address, port, sim_card_number } = req.body;
    
    // 查找设备连接配置
    const connection = await DeviceConnection.findOne({ where: { device_code } });
    if (!connection) {
      return res.status(404).json({
        code: 404,
        msg: '设备连接配置不存在'
      });
    }
    
    // 更新连接配置
    const updateData = {};
    if (baud_rate) updateData.baud_rate = baud_rate;
    if (data_bits) updateData.data_bits = data_bits;
    if (stop_bits) updateData.stop_bits = stop_bits;
    if (parity) updateData.parity = parity;
    if (protocol_type) updateData.protocol_type = protocol_type;
    if (ip_address) updateData.ip_address = ip_address;
    if (port) updateData.port = port;
    if (sim_card_number) updateData.sim_card_number = sim_card_number;
    
    await connection.update(updateData);
    
    res.json({
      code: 200,
      msg: '更新成功',
      data: connection
    });
  } catch (error) {
    console.error('更新设备连接配置失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 获取设备数据
exports.getData = async (req, res) => {
  try {
    const { device_code, start_time, end_time, limit = 100 } = req.query;
    
    const where = { device_code };
    if (start_time) {
      where.collect_time = { [Op.gte]: new Date(start_time) };
    }
    if (end_time) {
      where.collect_time = {
        ...where.collect_time,
        [Op.lte]: new Date(end_time)
      };
    }
    
    const data = await RawData.findAll({
      where,
      order: [['collect_time', 'DESC']],
      limit: parseInt(limit)
    });
    
    res.json({
      code: 200,
      msg: '查询成功',
      data
    });
  } catch (error) {
    console.error('获取设备数据失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 采集设备数据
exports.collectData = async (req, res) => {
  try {
    const { device_code } = req.body;
    
    if (!device_code) {
      return res.status(400).json({
        code: 400,
        msg: '设备编号不能为空'
      });
    }
    
    const deviceService = require('../services/deviceService');
    const result = await deviceService.collectData(device_code);
    
    res.json({
      code: 200,
      msg: '采集成功',
      data: result
    });
  } catch (error) {
    console.error('采集设备数据失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 批量采集设备数据
exports.collectBatchData = async (req, res) => {
  try {
    const deviceService = require('../services/deviceService');
    const results = await deviceService.collectBatchData();
    
    res.json({
      code: 200,
      msg: '批量采集成功',
      data: results
    });
  } catch (error) {
    console.error('批量采集设备数据失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};