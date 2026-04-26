const express = require('express');
const router = express.Router();
const userRoutes = require('./user');
const deviceRoutes = require('./device');

// 挂载路由
router.use('/user', userRoutes);
router.use('/device', deviceRoutes);

module.exports = router;