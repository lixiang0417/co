const express = require('express');
const productController = require('../controllers/product.controller');
const conversationController = require('../controllers/conversation.controller');
const quoteController = require('../controllers/quote.controller');
const { auth, requireClient, requireRoles } = require('../middlewares/auth');

const router = express.Router();

router.get('/products', productController.listForMiniProgram);
router.get('/products/categories', productController.listCategoriesForMiniProgram);
router.get('/products/:id', productController.getMiniProgramProductDetail);

router.use(auth, requireClient('mp'), requireRoles('customer'));

router.post('/conversations', conversationController.createMiniProgramConversation);
router.get('/conversations/:id', conversationController.getMiniProgramConversationDetail);
router.post('/conversations/:id/messages', conversationController.addMiniProgramMessage);
router.get('/conversations/:id/draft-quote', quoteController.getConversationQuoteForMiniProgram);
router.get('/quotes', quoteController.listMiniProgramQuotes);
router.get('/quotes/:id', quoteController.getMiniProgramQuoteDetail);

module.exports = router;
