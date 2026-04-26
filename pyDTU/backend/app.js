const express = require('express');
const cors = require('cors');
const routes = require('./routes');
// 加载数据库
const sequelize = require('./config/database');
const { limiter, securityHeaders } = require('./middlewares/security');
require('dotenv').config();

const app = express();
const port = process.env.PORT || 3001;

// 中间件
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(limiter);
app.use(securityHeaders);

// 根路径API，用于处理登录、退出等
const userController = require('./controllers/user');
app.post('/api/login', userController.login);
app.post('/api/register', userController.register);
app.post('/api/forgot-password', userController.forgotPassword);
app.post('/api/logout', userController.logout);
app.get('/api/getInfo', userController.getInfo);
app.get('/api/captchaImage', userController.getCodeImg);

// 设备相关路由
app.use('/api', routes);

// 健康检查
app.get('/health', (req, res) => {
  res.json({
    code: 200,
    msg: '服务正常运行'
  });
});

// 启动服务器
app.listen(port, () => {
  console.log(`服务器运行在 http://localhost:${port}`);
});

module.exports = app;