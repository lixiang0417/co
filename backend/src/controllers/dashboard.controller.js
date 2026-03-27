const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const { Conversation, Ticket, Quote } = require('../models');

exports.getWebDashboardStats = asyncHandler(async (req, res) => {
  const merchant_id = req.auth.merchant_id;

  const [
    conversation_total,
    conversation_handoff,
    ticket_open,
    quote_draft
  ] = await Promise.all([
    Conversation.count({ where: { merchant_id } }),
    Conversation.count({ where: { merchant_id, status: 'handoff' } }),
    Ticket.count({ where: { merchant_id, status: 'open' } }),
    Quote.count({ where: { merchant_id, status: 'draft' } })
  ]);

  return success(
    res,
    {
      conversation_total,
      conversation_handoff,
      ticket_open,
      quote_draft
    },
    '获取看板数据成功'
  );
});
