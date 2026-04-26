const { DataTypes } = require('sequelize');
const sequelize = require('../config/database');
const Device = require('./Device');

const DeviceConnection = sequelize.define('DeviceConnection', {
  id: {
    type: DataTypes.INTEGER,
    autoIncrement: true,
    primaryKey: true,
    comment: '自增主键'
  },
  device_code: {
    type: DataTypes.STRING(50),
    allowNull: false,
    unique: true,
    comment: '设备编号 (唯一)',
    references: {
      model: Device,
      key: 'device_code'
    },
    onDelete: 'CASCADE'
  },
  baud_rate: {
    type: DataTypes.INTEGER,
    defaultValue: 9600,
    comment: '波特率'
  },
  data_bits: {
    type: DataTypes.TINYINT,
    defaultValue: 8,
    comment: '数据位'
  },
  stop_bits: {
    type: DataTypes.TINYINT,
    defaultValue: 1,
    comment: '停止位'
  },
  parity: {
    type: DataTypes.CHAR(1),
    defaultValue: 'N',
    comment: '校验位：N=无，E=偶，O=奇'
  },
  protocol_type: {
    type: DataTypes.STRING(20),
    defaultValue: 'MODBUS',
    comment: '协议类型'
  },
  ip_address: {
    type: DataTypes.STRING(20),
    comment: 'IP 地址'
  },
  port: {
    type: DataTypes.INTEGER,
    comment: '端口号'
  },
  sim_card_number: {
    type: DataTypes.STRING(20),
    comment: 'SIM 卡号'
  },
  created_at: {
    type: DataTypes.DATE,
    defaultValue: DataTypes.NOW,
    comment: '创建时间'
  },
  updated_at: {
    type: DataTypes.DATE,
    defaultValue: DataTypes.NOW,
    onUpdate: DataTypes.NOW,
    comment: '更新时间'
  }
}, {
  tableName: 'device_connection',
  timestamps: false,
  indexes: [
    {
      unique: true,
      fields: ['device_code'],
      name: 'uk_device_code'
    }
  ]
});

// 关联关系
DeviceConnection.belongsTo(Device, { foreignKey: 'device_code' });

module.exports = DeviceConnection;