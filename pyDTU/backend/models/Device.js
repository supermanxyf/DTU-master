const { DataTypes } = require('sequelize');
const sequelize = require('../config/database');
const User = require('./User');

const Device = sequelize.define('Device', {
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
    comment: '设备编号 (唯一)'
  },
  device_name: {
    type: DataTypes.STRING(100),
    allowNull: false,
    comment: '设备名称'
  },
  device_description: {
    type: DataTypes.STRING(200),
    comment: '设备描述'
  },
  device_type: {
    type: DataTypes.ENUM('WATER', 'PRESSURE'),
    allowNull: false,
    comment: '设备类型：WATER=水表，PRESSURE=水压'
  },
  status: {
    type: DataTypes.ENUM('ONLINE', 'OFFLINE'),
    defaultValue: 'OFFLINE',
    comment: '设备状态'
  },
  current_reading: {
    type: DataTypes.DECIMAL(10, 3),
    defaultValue: 0.000,
    comment: '当前读数'
  },
  cumulative_usage: {
    type: DataTypes.DECIMAL(10, 2),
    defaultValue: 0.00,
    comment: '累计用水量'
  },
  unit: {
    type: DataTypes.STRING(10),
    defaultValue: 'm³',
    comment: '计量单位'
  },
  installation_location: {
    type: DataTypes.STRING(100),
    comment: '安装位置'
  },
  initial_reading: {
    type: DataTypes.DECIMAL(10, 2),
    defaultValue: 0.00,
    comment: '初始安装读数'
  },
  owner_id: {
    type: DataTypes.INTEGER,
    comment: '设备负责人 ID',
    references: {
      model: User,
      key: 'id'
    },
    onDelete: 'SET NULL'
  },
  created_by: {
    type: DataTypes.INTEGER,
    comment: '创建人 ID',
    references: {
      model: User,
      key: 'id'
    },
    onDelete: 'SET NULL'
  },
  updated_by: {
    type: DataTypes.INTEGER,
    comment: '更新人 ID',
    references: {
      model: User,
      key: 'id'
    },
    onDelete: 'SET NULL'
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
  tableName: 'device_info',
  timestamps: false,
  indexes: [
    {
      unique: true,
      fields: ['device_code'],
      name: 'uk_device_code'
    },
    {
      fields: ['device_type'],
      name: 'idx_device_type'
    },
    {
      fields: ['status'],
      name: 'idx_status'
    }
  ]
});

// 关联关系
Device.belongsTo(User, { as: 'owner', foreignKey: 'owner_id' });
Device.belongsTo(User, { as: 'creator', foreignKey: 'created_by' });
Device.belongsTo(User, { as: 'updater', foreignKey: 'updated_by' });

module.exports = Device;