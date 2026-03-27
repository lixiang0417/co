const ApiError = require('../utils/ApiError');
const {
  sequelize,
  Conversation,
  Ticket,
  User
} = require('../models');

async function listTicketsForMerchant({ merchant_id, status, page = 1, page_size = 20 }) {
  const limit = Math.min(Math.max(Number(page_size) || 20, 1), 50);
  const currentPage = Math.max(Number(page) || 1, 1);
  const offset = (currentPage - 1) * limit;

  const where = {
    merchant_id: Number(merchant_id)
  };
  if (status) {
    where.status = status;
  }

  const { rows, count } = await Ticket.findAndCountAll({
    where,
    include: [
      { model: Conversation, as: 'conversation', attributes: ['id', 'user_id', 'status', 'summary'] },
      { model: User, as: 'assignee', attributes: ['id', 'nickname', 'phone', 'role'] }
    ],
    order: [
      ['updated_at', 'DESC'],
      ['id', 'DESC']
    ],
    limit,
    offset
  });

  return {
    list: rows.map((r) => (r && typeof r.toJSON === 'function' ? r.toJSON() : r)),
    pagination: {
      page: currentPage,
      page_size: limit,
      total: count,
      total_pages: Math.ceil(count / limit)
    }
  };
}

async function getTicketDetail(ticket_id, merchant_id) {
  const ticket = await Ticket.findOne({
    where: {
      id: ticket_id,
      merchant_id
    },
    include: [
      { model: Conversation, as: 'conversation', attributes: ['id', 'user_id', 'status', 'summary'] },
      { model: User, as: 'assignee', attributes: ['id', 'nickname', 'phone', 'role'] }
    ]
  });

  if (!ticket) {
    throw new ApiError(404, '工单不存在');
  }

  return ticket;
}

async function createTicket({ conversation_id, merchant_id, assigned_to, status, reason, payload }) {
  const conversation = await Conversation.findOne({
    where: {
      id: conversation_id,
      merchant_id
    }
  });

  if (!conversation) {
    throw new ApiError(404, '对应会话不存在');
  }

  if (assigned_to) {
    const assignee = await User.findOne({
      where: {
        id: assigned_to,
        merchant_id,
        status: 1
      }
    });

    if (!assignee || !['staff', 'admin'].includes(assignee.role)) {
      throw new ApiError(400, 'assigned_to 不是当前商家的有效员工');
    }
  }

  const transaction = await sequelize.transaction();
  try {
    const ticket = await Ticket.create(
      {
        conversation_id,
        merchant_id,
        assigned_to: assigned_to || null,
        status: status || 'open',
        reason: reason || null,
        payload: payload || null
      },
      { transaction }
    );

    await Conversation.update(
      {
        status: 'handoff',
        updated_at: new Date()
      },
      {
        where: { id: conversation_id },
        transaction
      }
    );

    await transaction.commit();

    return getTicketDetail(ticket.id, merchant_id);
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

module.exports = {
  createTicket,
  getTicketDetail,
  listTicketsForMerchant
};
