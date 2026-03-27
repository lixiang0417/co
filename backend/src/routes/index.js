const express = require('express');
const authRoutes = require('./auth.routes');
const mpRoutes = require('./mp.routes');
const webRoutes = require('./web.routes');

const router = express.Router();

router.use('/auth', authRoutes);
router.use('/mp', mpRoutes);
router.use('/web', webRoutes);

module.exports = router;
