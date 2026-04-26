const express = require('express');
const router = express.Router();
const userController = require('../controllers/user');
const authMiddleware = require('../middlewares/auth');

// 登录、注册和验证码不需要认证
router.post('/login', userController.login);
router.post('/register', userController.register);
router.get('/captchaImage', userController.getCodeImg);

// 其他接口需要认证
router.post('/logout', authMiddleware, userController.logout);
router.get('/getInfo', authMiddleware, userController.getInfo);

// 个人中心相关接口
router.get('/profile', authMiddleware, userController.getInfo);
router.put('/profile', authMiddleware, userController.updateProfile);
router.put('/profile/updatePwd', authMiddleware, userController.changePassword);

module.exports = router;