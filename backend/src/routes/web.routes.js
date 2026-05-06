const express = require('express');
const productController = require('../controllers/product.controller');
const conversationController = require('../controllers/conversation.controller');
const ticketController = require('../controllers/ticket.controller');
const quoteController = require('../controllers/quote.controller');
const aiController = require('../controllers/ai.controller');
const kbController = require('../controllers/kb.controller');
const dashboardController = require('../controllers/dashboard.controller');
const { auth, requireClient, requireRoles } = require('../middlewares/auth');

const router = express.Router();

router.use(auth, requireClient('web'), requireRoles('staff', 'admin'));

router.get('/products', productController.listForWeb);
router.post('/products', productController.createForWeb);
router.put('/products/:id', productController.updateForWeb);
router.delete('/products/:id', productController.disableForWeb);
router.get('/dashboard/stats', dashboardController.getWebDashboardStats);

router.get('/conversations', conversationController.listWebConversations);
router.get('/conversations/:id', conversationController.getWebConversationDetail);
router.patch('/conversations/:id/human-takeover', conversationController.setWebHumanTakeover);
router.post('/conversations/:id/messages', conversationController.addWebMessage);
router.post('/conversations/:id/ai-reply', aiController.generateWebConversationReply);
router.get('/tickets', ticketController.listTickets);
router.post('/tickets', ticketController.createTicket);
router.get('/tickets/:id', ticketController.getTicketDetail);
router.get('/quotes', quoteController.listQuotesForWeb);
router.post('/quotes/ai-suggest', aiController.generateWebQuoteSuggestion);
router.get('/quotes/latest-by-conversation/:conversationId', quoteController.getLatestConversationQuoteForWeb);
router.post('/quotes/generate', quoteController.generateQuote);
router.put('/quotes/:id', quoteController.updateQuote);
router.get('/quotes/:id', quoteController.getQuoteDetail);

// Knowledge base / RAG
router.post('/kb/reindex', kbController.reindexKnowledgeBase);

module.exports = router;
