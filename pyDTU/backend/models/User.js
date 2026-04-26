const { DataTypes } = require('sequelize');
const sequelize = require('../config/database');

const User = sequelize.define('User', {
  id: {
    type: DataTypes.INTEGER,
    autoIncrement: true,
    primaryKey: true,
    comment: '自增主键'
  },
  username: {
    type: DataTypes.STRING(50),
    allowNull: false,
    unique: true,
    comment: '用户名'
  },
  password: {
    type: DataTypes.STRING(255),
    allowNull: false,
    comment: '密码 (加密存储)'
  },
  real_name: {
    type: DataTypes.STRING(50),
    comment: '真实姓名'
  },
  email: {
    type: DataTypes.STRING(100),
    comment: '邮箱'
  },
  phone: {
    type: DataTypes.STRING(20),
    comment: '手机号码'
  },
  role: {
    type: DataTypes.ENUM('ADMIN', 'OPERATOR', 'VIEWER'),
    defaultValue: 'VIEWER',
    comment: '角色：管理员/操作员/查看者'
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
  tableName: 'users',
  timestamps: false,
  indexes: [
    {
      unique: true,
      fields: ['username'],
      name: 'uk_username'
    }
  ]
});

module.exports = User;