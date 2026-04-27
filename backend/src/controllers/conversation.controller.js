const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const conversationService = require('../services/conversation.service');
const aiProxyService = require('../services/aiProxy.service');
const { startSse, sendSse, endSse } = require('../utils/sse');

exports.createMiniProgramConversation = asyncHandler(async (req, res) => {
  const data = await conversationService.createConversation({
    merchant_id: Number(req.body.merchant_id),
    user_id: req.auth.user_id,
    summary: req.body.summary,
    first_message: req.body.first_message,
    first_meta: req.body.first_meta
  });

  return success(res, data, '会话创建成功', 201);
});

exports.getMiniProgramConversationDetail = asyncHandler(async (req, res) => {
  const data = await conversationService.getConversationDetailForUser(
    Number(req.params.id),
    req.auth.user_id
  );
  return success(res, data, '获取会话详情成功');
});

exports.getWebConversationDetail = asyncHandler(async (req, res) => {
  const data = await conversationService.getConversationDetailForMerchant(
    Number(req.params.id),
    req.auth.merchant_id
  );
  return success(res, data, '获取会话详情成功');
});

exports.listWebConversations = asyncHandler(async (req, res) => {
  const data = await conversationService.listConversationsForMerchant({
    merchant_id: req.auth.merchant_id,
    status: req.query.status || '',
    keyword: req.query.keyword || '',
    page: req.query.page,
    page_size: req.query.page_size
  });
  return success(res, data, '获取会话列表成功');
});

exports.addMiniProgramMessage = asyncHandler(async (req, res) => {
  const data = await conversationService.addCustomerMessage({
    conversation_id: Number(req.params.id),
    user_id: req.auth.user_id,
    content: req.body.content,
    meta: req.body.meta
  });
  return success(res, data, '消息写入成功', 201);
});

exports.streamMiniProgramMessage = async (req, res, next) => {
  let streamStarted = false;

  try {
    const conversation_id = Number(req.params.id);
    const data = await conversationService.addCustomerMessage({
      conversation_id,
      user_id: req.auth.user_id,
      content: req.body.content,
      meta: req.body.meta,
      skip_ai: true
    });

    startSse(res);
    streamStarted = true;
    sendSse(res, 'message_saved', {
      conversation_id,
      messages: data.messages || []
    });

    const aiFlow = await aiProxyService.streamAutoReplyForConversation({
      conversation_id,
      onEvent: async (event, payload) => {
        sendSse(res, event, payload || {});
      }
    });

    sendSse(res, 'done', {
      ok: Boolean(aiFlow && aiFlow.ok),
      conversation_id
    });
    endSse(res);
  } catch (error) {
    if (!streamStarted) {
      return next(error);
    }

    sendSse(res, 'error', {
      message: error.message || 'stream failed'
    });
    sendSse(res, 'done', { ok: false });
    endSse(res);
  }
};

exports.addWebMessage = asyncHandler(async (req, res) => {
  const data = await conversationService.addMerchantMessage({
    conversation_id: Number(req.params.id),
    merchant_id: req.auth.merchant_id,
    sender: req.body.sender,
    content: req.body.content,
    meta: req.body.meta
  });
  return success(res, data, '消息写入成功', 201);
});
