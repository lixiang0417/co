const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const quoteService = require('../services/quote.service');

exports.generateQuote = asyncHandler(async (req, res) => {
  const data = await quoteService.generateQuote({
    merchant_id: req.auth.merchant_id,
    user_id: Number(req.body.user_id),
    conversation_id: req.body.conversation_id ? Number(req.body.conversation_id) : null,
    ticket_id: req.body.ticket_id ? Number(req.body.ticket_id) : null,
    status: req.body.status,
    remark: req.body.remark,
    items: req.body.items || []
  });

  return success(res, data, '报价单生成成功', 201);
});

exports.updateQuote = asyncHandler(async (req, res) => {
  const data = await quoteService.updateQuote({
    quote_id: Number(req.params.id),
    merchant_id: req.auth.merchant_id,
    status: req.body.status,
    remark: req.body.remark,
    items: req.body.items
  });

  return success(res, data, '报价单更新成功');
});

exports.getQuoteDetail = asyncHandler(async (req, res) => {
  const data = await quoteService.getQuoteDetail(Number(req.params.id), req.auth.merchant_id);
  return success(res, data, '获取报价单成功');
});

exports.getLatestConversationQuoteForWeb = asyncHandler(async (req, res) => {
  const data = await quoteService.getLatestConversationQuote({
    conversation_id: Number(req.params.conversationId),
    merchant_id: req.auth.merchant_id
  });
  return success(res, data, data ? '获取会话最新报价单成功' : '当前会话暂无报价单');
});

exports.listQuotesForWeb = asyncHandler(async (req, res) => {
  const data = await quoteService.listQuotesForMerchant({
    merchant_id: req.auth.merchant_id,
    status: req.query.status || '',
    page: req.query.page,
    page_size: req.query.page_size
  });
  return success(res, data, '获取报价单列表成功');
});

exports.listMiniProgramQuotes = asyncHandler(async (req, res) => {
  const data = await quoteService.listCustomerQuotes({
    user_id: req.auth.user_id,
    merchant_id: req.query.merchant_id ? Number(req.query.merchant_id) : null,
    page: req.query.page,
    page_size: req.query.page_size
  });

  return success(res, data, '获取报价列表成功');
});

exports.getMiniProgramQuoteDetail = asyncHandler(async (req, res) => {
  const data = await quoteService.getCustomerQuoteDetail(Number(req.params.id), req.auth.user_id);
  return success(res, data, '获取报价单详情成功');
});

exports.generateMiniProgramIntentQuote = asyncHandler(async (req, res) => {
  const data = await quoteService.generateIntentQuoteFromMiniProgram({
    user_id: req.auth.user_id,
    conversation_id: Number(req.params.id),
    remark: req.body.remark,
    items: req.body.items || []
  });

  return success(res, data, 'intent quote generated', 201);
});

exports.getConversationQuoteForMiniProgram = asyncHandler(async (req, res) => {
  const data = await quoteService.getLatestConversationQuote({
    conversation_id: Number(req.params.id),
    user_id: req.auth.user_id
  });
  return success(res, data, data ? '获取会话最新报价单成功' : '当前会话暂无报价单');
});
