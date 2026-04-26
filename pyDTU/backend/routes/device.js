const express = require('express');
const router = express.Router();
const deviceController = require('../controllers/device');
const authMiddleware = require('../middlewares/auth');

// 所有设备接口都需要认证
router.get('/list', authMiddleware, deviceController.list);
router.get('/:id', authMiddleware, deviceController.get);
router.post('/', authMiddleware, deviceController.create);
router.put('/:id', authMiddleware, deviceController.update);
router.delete('/:id', authMiddleware, deviceController.delete);
router.put('/connection/:device_code', authMiddleware, deviceController.updateConnection);
router.get('/data/list', authMiddleware, deviceController.getData);
router.post('/data/collect', authMiddleware, deviceController.collectData);
router.post('/data/collect/batch', authMiddleware, deviceController.collectBatchData);

module.exports = router;