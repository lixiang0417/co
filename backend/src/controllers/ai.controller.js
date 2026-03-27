const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const aiProxyService = require('../services/aiProxy.service');
const conversationService = require('../services/conversation.service');

exports.generateWebConversationReply = asyncHandler(async (req, res) => {
  const conversation_id = Number(req.params.id);
  const save_as_message = Boolean(req.body.save_as_message);

  const data = await aiProxyService.generateWebReplySuggestion({
    conversation_id,
    merchant_id: req.auth.merchant_id,
    save_as_message
  });

  if (save_as_message) {
    data.conversation = await conversationService.getConversationDetailForMerchant(
      conversation_id,
      req.auth.merchant_id
    );
  }

  return success(res, data, save_as_message ? 'AI 回复已写入会话' : 'AI 回复建议生成成功');
});

exports.generateWebQuoteSuggestion = asyncHandler(async (req, res) => {
  const data = await aiProxyService.generateWebQuoteSuggestion({
    merchant_id: req.auth.merchant_id,
    conversation_id: req.body.conversation_id ? Number(req.body.conversation_id) : null,
    ticket_id: req.body.ticket_id ? Number(req.body.ticket_id) : null,
    user_id: req.body.user_id ? Number(req.body.user_id) : null,
    budget: req.body.budget !== undefined && req.body.budget !== null && req.body.budget !== ''
      ? Number(req.body.budget)
      : null,
    top_k: req.body.top_k ? Number(req.body.top_k) : null
  });

  return success(res, data, 'AI 报价建议生成成功');
});
