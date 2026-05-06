const express = require('express');
const productController = require('../controllers/product.controller');
const conversationController = require('../controllers/conversation.controller');
const quoteController = require('../controllers/quote.controller');
const { auth, requireClient, requireRoles } = require('../middlewares/auth');
const { cacheResponse } = require('../middlewares/cache');
const config = require('../config/env');

const router = express.Router();

router.get(
  '/products',
  cacheResponse({
    ttl: config.cache.productTtl,
    keyBuilder: (req) => `mp:products:${Number(req.query.merchant_id) || 0}:${req.originalUrl}`
  }),
  productController.listForMiniProgram
);
router.get(
  '/products/categories',
  cacheResponse({
    ttl: config.cache.categoryTtl,
    keyBuilder: (req) => `mp:categories:${Number(req.query.merchant_id) || 0}:${req.originalUrl}`
  }),
  productController.listCategoriesForMiniProgram
);
router.get(
  '/products/:id',
  cacheResponse({
    ttl: config.cache.productTtl,
    keyBuilder: (req) => `mp:product-detail:${Number(req.query.merchant_id) || 0}:${Number(req.params.id) || 0}:${req.originalUrl}`
  }),
  productController.getMiniProgramProductDetail
);

router.use(auth, requireClient('mp'), requireRoles('customer'));

router.post('/conversations', conversationController.createMiniProgramConversation);
router.get('/conversations/:id', conversationController.getMiniProgramConversationDetail);
router.get('/conversations/:id/events', conversationController.subscribeMiniProgramConversationEvents);
router.post('/conversations/:id/messages', conversationController.addMiniProgramMessage);
router.post('/conversations/:id/messages/stream', conversationController.streamMiniProgramMessage);
router.post('/conversations/:id/messages/aistream', conversationController.streamMiniProgramMessage);
router.post('/conversations/:id/messages/ai-stream', conversationController.streamMiniProgramMessage);
router.post('/conversations/:id/intent-quote', quoteController.generateMiniProgramIntentQuote);
router.get('/conversations/:id/draft-quote', quoteController.getConversationQuoteForMiniProgram);
router.get('/quotes', quoteController.listMiniProgramQuotes);
router.get('/quotes/:id', quoteController.getMiniProgramQuoteDetail);

module.exports = router;
