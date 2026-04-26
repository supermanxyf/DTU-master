const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
// 加载用户模型
const UserModel = require('../models/User');
const { Op } = require('sequelize');
require('dotenv').config();

// 验证码存储
const captchaStore = new Map();

// 生成随机数字验证码
function generateCode() {
  return Math.floor(1000 + Math.random() * 9000).toString();
}

// 生成验证码图片（Base64格式）
function generateCaptchaImage(code) {
  // 这里使用一个简单的Base64编码的图片，实际应用中应该使用canvas生成真实的验证码图片
  // 为了演示，我们使用一个包含验证码的简单图片
  const base64Image = `R0lGODlhAQABAIAAAP///wAAACH5BAEAAAAALAAAAAABAAEAAAICRAEAOw==`;
  return base64Image;
}



// 用户登录
exports.login = async (req, res) => {
  try {
    const { username, password, code, uuid } = req.body;
    
    // 验证验证码
    if (uuid && code) {
      const captcha = captchaStore.get(uuid);
      if (!captcha) {
        return res.json({
          code: 401,
          msg: '验证码已过期'
        });
      }
      if (Date.now() > captcha.expire) {
        captchaStore.delete(uuid);
        return res.json({
          code: 401,
          msg: '验证码已过期'
        });
      }
      if (code !== captcha.code) {
        return res.json({
          code: 401,
          msg: '验证码错误'
        });
      }
      // 验证成功后删除验证码
      captchaStore.delete(uuid);
    }
    
    // 从数据库中查询用户
    const user = await UserModel.findOne({ where: { username } });
    if (!user) {
      return res.json({
        code: 401,
        msg: '用户名或密码错误'
      });
    }
    
    // 验证密码
    let isPasswordValid = false;
    if (user.password.startsWith('$2a$')) {
      // 密码已加密，使用bcrypt验证
      isPasswordValid = await bcrypt.compare(password, user.password);
    } else {
      // 密码未加密，直接比较
      isPasswordValid = (password === user.password);
    }
    
    if (!isPasswordValid) {
      return res.json({
        code: 401,
        msg: '用户名或密码错误'
      });
    }
    
    // 生成token
    const token = jwt.sign(
      { id: user.id, username: user.username, role: user.role },
      process.env.JWT_SECRET || 'your_jwt_secret_key',
      { expiresIn: process.env.JWT_EXPIRES_IN || '24h' }
    );
    
    res.json({
      code: 200,
      msg: '登录成功',
      token: token,
      user: {
        id: user.id,
        username: user.username,
        real_name: user.real_name,
        email: user.email,
        role: user.role
      }
    });
  } catch (error) {
    console.error('登录失败:', error);
    res.json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 用户注册
exports.register = async (req, res) => {
  try {
    const { username, password, real_name, email, role, registerCode, code, uuid } = req.body;
    
    // 验证验证码
    if (uuid && code) {
      const captcha = captchaStore.get(uuid);
      if (!captcha) {
        return res.json({
          code: 401,
          msg: '验证码已过期'
        });
      }
      if (Date.now() > captcha.expire) {
        captchaStore.delete(uuid);
        return res.json({
          code: 401,
          msg: '验证码已过期'
        });
      }
      if (code !== captcha.code) {
        return res.json({
          code: 401,
          msg: '验证码错误'
        });
      }
      // 验证成功后删除验证码
      captchaStore.delete(uuid);
    }
    
    // 检查用户名是否已存在
    const existingUser = await UserModel.findOne({ where: { username } });
    if (existingUser) {
      return res.status(400).json({
        code: 400,
        msg: '用户名已存在'
      });
    }
    
    // 注册码验证
    let userRole = 'VIEWER'; // 默认角色为查看者
    if (registerCode) {
      if (registerCode === '1') {
        userRole = 'ADMIN';
      } else if (registerCode === '2') {
        userRole = 'OPERATOR';
      }
    }
    
    // 如果用户指定了角色且提供了正确的注册码，使用用户指定的角色
    if (role && (userRole === 'ADMIN' || userRole === 'OPERATOR')) {
      userRole = role;
    }
    
    // 加密密码
    const hashedPassword = bcrypt.hashSync(password, 10);
    
    // 创建用户
    const user = await UserModel.create({
      username,
      password: hashedPassword,
      real_name,
      email,
      role: userRole
    });
    
    res.json({
      code: 200,
      msg: '注册成功',
      data: {
        id: user.id,
        username: user.username,
        real_name: user.real_name,
        email: user.email,
        role: user.role
      }
    });
  } catch (error) {
    console.error('注册失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 忘记密码
exports.forgotPassword = async (req, res) => {
  try {
    const { username, email, code, uuid, password } = req.body;
    
    // 验证必填字段
    if (!username || !email || !password || !code || !uuid) {
      return res.status(400).json({
        code: 400,
        msg: '请填写完整的信息'
      });
    }
    
    // 验证用户名格式
    if (username.length < 2 || username.length > 20) {
      return res.status(400).json({
        code: 400,
        msg: '用户名长度必须介于 2 和 20 之间'
      });
    }
    
    // 验证邮箱格式
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      return res.status(400).json({
        code: 400,
        msg: '请输入正确的邮箱格式'
      });
    }
    
    // 验证密码格式
    if (password.length < 5 || password.length > 20) {
      return res.status(400).json({
        code: 400,
        msg: '密码长度必须介于 5 和 20 之间'
      });
    }
    if (/[<>'"|\\]/.test(password)) {
      return res.status(400).json({
        code: 400,
        msg: '密码不能包含非法字符：< > \" \' \\ |'
      });
    }
    
    // 验证验证码
    const captcha = captchaStore.get(uuid);
    if (!captcha) {
      return res.json({
        code: 401,
        msg: '验证码已过期'
      });
    }
    if (Date.now() > captcha.expire) {
      captchaStore.delete(uuid);
      return res.json({
        code: 401,
        msg: '验证码已过期'
      });
    }
    if (code !== captcha.code) {
      return res.json({
        code: 401,
        msg: '验证码错误'
      });
    }
    // 验证成功后删除验证码
    captchaStore.delete(uuid);
    
    // 查找用户
    const user = await UserModel.findOne({ where: { username } });
    if (!user) {
      return res.status(400).json({
        code: 400,
        msg: '用户不存在'
      });
    }
    
    // 验证邮箱
    if (user.email !== email) {
      return res.status(400).json({
        code: 400,
        msg: '邮箱与账号不匹配'
      });
    }
    
    // 加密密码
    const hashedPassword = bcrypt.hashSync(password, 10);
    
    // 更新密码
    await UserModel.update({ password: hashedPassword }, { where: { username } });
    
    res.json({
      code: 200,
      msg: '密码重置成功'
    });
  } catch (error) {
    console.error('密码重置失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 退出登录
exports.logout = async (req, res) => {
  try {
    // 退出登录逻辑
    // 在实际应用中，这里可以处理 token 失效等操作
    res.json({
      code: 200,
      msg: '退出成功'
    });
  } catch (error) {
    console.error('退出登录失败:', error);
    res.status(500).json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 获取验证码
exports.getCodeImg = async (req, res) => {
  try {
    // 生成随机UUID
    const uuid = Math.random().toString(36).substring(2, 15) + Math.random().toString(36).substring(2, 15);
    // 生成随机数字验证码
    const code = generateCode();
    // 存储验证码状态（有效期5分钟）
    captchaStore.set(uuid, {
      code,
      expire: Date.now() + 5 * 60 * 1000
    });
    // 返回验证码信息
    res.json({
      code: 200,
      msg: '获取验证码成功',
      captchaEnabled: true,
      img: code, // 直接返回验证码数字
      uuid: uuid
    });
  } catch (error) {
    console.error('获取验证码失败:', error);
    res.json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 获取用户信息
exports.getInfo = async (req, res) => {
  try {
    // 从请求头中获取token
    const token = req.headers.authorization?.replace('Bearer ', '');
    if (!token) {
      return res.json({
        code: 401,
        msg: '未提供token'
      });
    }
    
    // 验证token
    let decoded;
    try {
      decoded = jwt.verify(token, process.env.JWT_SECRET || 'your_jwt_secret_key');
    } catch (err) {
      console.error('token验证失败:', err);
      return res.json({
        code: 401,
        msg: '登录状态已过期'
      });
    }
    const userId = decoded.id;
    
    // 从数据库中查询用户信息
    const user = await UserModel.findByPk(userId);
    if (!user) {
      return res.json({
        code: 401,
        msg: '用户不存在'
      });
    }
    
    // 根据用户角色生成权限
    let permissions = [];
    if (user.role === 'ADMIN') {
      permissions = ['*:*:*'];
    } else if (user.role === 'OPERATOR') {
      permissions = ['device:read', 'device:write'];
    } else {
      permissions = ['device:read'];
    }
    
    res.json({
      code: 200,
      msg: '获取用户信息成功',
      data: {
        id: user.id,
        userName: user.username,
        nickName: user.real_name,
        email: user.email,
        phonenumber: user.phone,
        role: user.role,
        createTime: user.created_at
      },
      permissions: permissions
    });
  } catch (error) {
    console.error('获取用户信息失败:', error);
    res.json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 更新用户个人信息
exports.updateProfile = async (req, res) => {
  try {
    // 从请求头中获取token
    const token = req.headers.authorization?.replace('Bearer ', '');
    if (!token) {
      return res.json({
        code: 401,
        msg: '未提供token'
      });
    }
    
    // 验证token
    let decoded;
    try {
      decoded = jwt.verify(token, process.env.JWT_SECRET || 'your_jwt_secret_key');
    } catch (err) {
      console.error('token验证失败:', err);
      return res.json({
        code: 401,
        msg: '登录状态已过期'
      });
    }
    const userId = decoded.id;
    
    // 获取更新数据（前端传递的字段名可能与数据库字段名不同）
    const { nickName, phonenumber, email } = req.body;
    
    // 构建更新对象
    const updateData = {};
    if (nickName !== undefined) updateData.real_name = nickName;
    if (email !== undefined) updateData.email = email;
    if (phonenumber !== undefined) updateData.phone = phonenumber;
    
    // 更新用户信息
    await UserModel.update(updateData, { where: { id: userId } });
    
    // 获取更新后的用户信息
    const updatedUser = await UserModel.findByPk(userId);
    
    res.json({
      code: 200,
      msg: '更新成功',
      data: {
        id: updatedUser.id,
        userName: updatedUser.username,
        nickName: updatedUser.real_name,
        email: updatedUser.email,
        phonenumber: updatedUser.phone,
        role: updatedUser.role,
        createTime: updatedUser.created_at
      }
    });
  } catch (error) {
    console.error('更新用户信息失败:', error);
    res.json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};

// 修改密码
exports.changePassword = async (req, res) => {
  try {
    // 从请求头中获取token
    const token = req.headers.authorization?.replace('Bearer ', '');
    if (!token) {
      return res.json({
        code: 401,
        msg: '未提供token'
      });
    }
    
    // 验证token
    let decoded;
    try {
      decoded = jwt.verify(token, process.env.JWT_SECRET || 'your_jwt_secret_key');
    } catch (err) {
      console.error('token验证失败:', err);
      return res.json({
        code: 401,
        msg: '登录状态已过期'
      });
    }
    const userId = decoded.id;
    
    // 获取密码数据（前端传递的字段名）
    const { oldPassword, newPassword } = req.body;
    
    // 验证密码
    if (!oldPassword || !newPassword) {
      return res.json({
        code: 400,
        msg: '请输入旧密码和新密码'
      });
    }
    
    // 从数据库中查询用户
    const user = await UserModel.findByPk(userId);
    if (!user) {
      return res.json({
        code: 401,
        msg: '用户不存在'
      });
    }
    
    // 验证旧密码
    let isPasswordValid = false;
    if (user.password.startsWith('$2a$')) {
      // 密码已加密，使用bcrypt验证
      isPasswordValid = await bcrypt.compare(oldPassword, user.password);
    } else {
      // 密码未加密，直接比较
      isPasswordValid = (oldPassword === user.password);
    }
    
    if (!isPasswordValid) {
      return res.json({
        code: 400,
        msg: '旧密码错误'
      });
    }
    
    // 加密新密码
    const hashedPassword = bcrypt.hashSync(newPassword, 10);
    
    // 更新密码
    await UserModel.update({ password: hashedPassword }, { where: { id: userId } });
    
    res.json({
      code: 200,
      msg: '密码修改成功'
    });
  } catch (error) {
    console.error('修改密码失败:', error);
    res.json({
      code: 500,
      msg: '服务器内部错误'
    });
  }
};