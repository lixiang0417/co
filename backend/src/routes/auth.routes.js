const express = require('express');
const authController = require('../controllers/auth.controller');
const { auth } = require('../middlewares/auth');

const router = express.Router();

router.post('/web-login', authController.webLogin);
router.post('/mp-login', authController.mpLogin);
router.post('/mp-register', authController.mpRegister);
router.get('/me', auth, authController.me);

module.exports = router;
