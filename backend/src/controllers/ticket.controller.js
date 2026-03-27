const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const ticketService = require('../services/ticket.service');

exports.createTicket = asyncHandler(async (req, res) => {
  const data = await ticketService.createTicket({
    conversation_id: Number(req.body.conversation_id),
    merchant_id: req.auth.merchant_id,
    assigned_to: req.body.assigned_to ? Number(req.body.assigned_to) : null,
    status: req.body.status,
    reason: req.body.reason,
    payload: req.body.payload
  });

  return success(res, data, '工单创建成功', 201);
});

exports.getTicketDetail = asyncHandler(async (req, res) => {
  const data = await ticketService.getTicketDetail(Number(req.params.id), req.auth.merchant_id);
  return success(res, data, '获取工单成功');
});

exports.listTickets = asyncHandler(async (req, res) => {
  const data = await ticketService.listTicketsForMerchant({
    merchant_id: req.auth.merchant_id,
    status: req.query.status || '',
    page: req.query.page,
    page_size: req.query.page_size
  });
  return success(res, data, '获取工单列表成功');
});
