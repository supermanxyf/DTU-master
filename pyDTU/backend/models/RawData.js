const { DataTypes } = require('sequelize');
const sequelize = require('../config/database');
const Device = require('./Device');

const RawData = sequelize.define('RawData', {
  id: {
    type: DataTypes.INTEGER,
    autoIncrement: true,
    primaryKey: true,
    comment: '自增主键'
  },
  device_code: {
    type: DataTypes.STRING(50),
    allowNull: false,
    comment: '设备编号',
    references: {
      model: Device,
      key: 'device_code'
    },
    onDelete: 'CASCADE'
  },
  raw_value: {
    type: DataTypes.DECIMAL(10, 3),
    allowNull: false,
    comment: '设备原始值，保留三位小数'
  },
  collect_time: {
    type: DataTypes.DATE,
    allowNull: false,
    defaultValue: DataTypes.NOW,
    comment: '采集时间'
  },
  created_at: {
    type: DataTypes.DATE,
    defaultValue: DataTypes.NOW,
    comment: '记录创建时间'
  },
  updated_at: {
    type: DataTypes.DATE,
    defaultValue: DataTypes.NOW,
    onUpdate: DataTypes.NOW,
    comment: '记录更新时间'
  }
}, {
  tableName: 'raw_data',
  timestamps: false,
  indexes: [
    {
      fields: ['device_code', 'collect_time'],
      name: 'idx_device_time',
      comment: '设备和时间索引'
    }
  ]
});

// 关联关系
RawData.belongsTo(Device, { foreignKey: 'device_code' });

module.exports = RawData;