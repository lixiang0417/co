const ApiError = require('../utils/ApiError');
const config = require('../config/env');
const aiProxyService = require('./aiProxy.service');
const quoteService = require('./quote.service');
const { broadcastConversationEvent } = require('../utils/sse');
const { Op, QueryTypes } = require('sequelize');
const {
  sequelize,
  Merchant,
  User,
  Conversation,
  Message
} = require('../models');

async function touchConversation(conversation_id, transaction) {
  await Conversation.update(
    { updated_at: new Date() },
    {
      where: { id: conversation_id },
      transaction
    }
  );
}

async function ensureCustomerUser(user_id, transaction) {
  const user = await User.findOne({
    where: {
      id: user_id,
      role: 'customer',
      status: 1
    },
    transaction
  });

  if (!user) {
    throw new ApiError(404, '客户不存在');
  }

  return user;
}

async function ensureMerchant(merchant_id, transaction) {
  const merchant = await Merchant.findOne({
    where: {
      id: merchant_id,
      status: 1
    },
    transaction
  });

  if (!merchant) {
    throw new ApiError(404, '商家不存在或已禁用');
  }

  return merchant;
}

function normalizeFirstMessage(first_message, first_meta) {
  if (!first_message) {
    return {
      content: null,
      meta: first_meta || null,
      sender: 'user'
    };
  }

  if (typeof first_message === 'string') {
    const content = String(first_message).trim();
    return {
      content: content || null,
      meta: first_meta || null,
      sender: 'user'
    };
  }

  if (typeof first_message === 'object' && !Array.isArray(first_message)) {
    const content = String(first_message.content || '').trim();
    return {
      content: content || null,
      meta: first_meta || first_message.meta || null,
      sender: 'user'
    };
  }

  return {
    content: null,
    meta: first_meta || null,
    sender: 'user'
  };
}

function toPlain(value) {
  return value && typeof value.toJSON === 'function' ? value.toJSON() : value;
}

async function maybeRunAiFlow(conversation_id) {
  if (!config.ai.enabled || !config.ai.autoReply) {
    return null;
  }

  return aiProxyService.safeAutoReplyForConversation(conversation_id);
}

async function attachLatestQuote(detail, user_id, merchant_id) {
  const latestQuote = await quoteService.getLatestConversationQuote({
    conversation_id: detail.id,
    user_id,
    merchant_id
  });

  const plain = toPlain(detail);
  plain.latest_quote = latestQuote ? toPlain(latestQuote) : null;
  return plain;
}

async function createConversation({ merchant_id, user_id, summary, first_message, first_meta }) {
  const transaction = await sequelize.transaction();

  try {
    await ensureMerchant(merchant_id, transaction);
    await ensureCustomerUser(user_id, transaction);

    const conversation = await Conversation.create(
      {
        merchant_id,
        user_id,
        status: 'active',
        summary: summary || null
      },
      { transaction }
    );

    const normalizedFirstMessage = normalizeFirstMessage(first_message, first_meta);

    if (normalizedFirstMessage.content) {
      await Message.create(
        {
          conversation_id: conversation.id,
          sender: normalizedFirstMessage.sender,
          content: normalizedFirstMessage.content,
          meta: normalizedFirstMessage.meta
        },
        { transaction }
      );
      await touchConversation(conversation.id, transaction);
    }

    await transaction.commit();

    const ai_flow = normalizedFirstMessage.content ? await maybeRunAiFlow(conversation.id) : null;
    const detail = await getConversationDetailForUser(conversation.id, user_id);
    return {
      ...toPlain(detail),
      ai_flow
    };
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function getConversationDetailForUser(conversation_id, user_id) {
  const conversation = await Conversation.findOne({
    where: {
      id: conversation_id,
      user_id
    },
    include: [
      {
        model: Message,
        as: 'messages',
        attributes: ['id', 'sender', 'content', 'meta', 'created_at'],
        separate: true,
        order: [['id', 'ASC']]
      },
      {
        model: User,
        as: 'customer',
        attributes: ['id', 'nickname', 'phone', 'wechat_openid', 'avatar_url']
      }
    ]
  });

  if (!conversation) {
    throw new ApiError(404, '会话不存在或无权访问');
  }

  return attachLatestQuote(conversation, user_id, null);
}

async function getConversationDetailForMerchant(conversation_id, merchant_id) {
  const conversation = await Conversation.findOne({
    where: {
      id: conversation_id,
      merchant_id
    },
    include: [
      {
        model: Message,
        as: 'messages',
        attributes: ['id', 'sender', 'content', 'meta', 'created_at'],
        separate: true,
        order: [['id', 'ASC']]
      },
      {
        model: User,
        as: 'customer',
        attributes: ['id', 'nickname', 'phone', 'wechat_openid', 'avatar_url']
      }
    ]
  });

  if (!conversation) {
    throw new ApiError(404, '会话不存在或无权访问');
  }

  return attachLatestQuote(conversation, null, merchant_id);
}

async function addCustomerMessage({ conversation_id, user_id, content, meta, skip_ai = false }) {
  if (!content || !String(content).trim()) {
    throw new ApiError(400, '消息内容不能为空');
  }

  const conversation = await Conversation.findOne({
    where: {
      id: conversation_id,
      user_id
    }
  });

  if (!conversation) {
    throw new ApiError(404, '会话不存在或无权访问');
  }

  const transaction = await sequelize.transaction();
  try {
    await Message.create(
      {
        conversation_id,
        sender: 'user',
        content: String(content).trim(),
        meta: meta || null
      },
      { transaction }
    );

    await touchConversation(conversation_id, transaction);
    await transaction.commit();

    const human_takeover = Boolean(conversation.is_human_taken_over);
    const ai_flow = skip_ai || human_takeover ? null : await maybeRunAiFlow(conversation_id);
    const detail = await getConversationDetailForUser(conversation_id, user_id);
    return {
      ...toPlain(detail),
      ai_flow,
      human_takeover
    };
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function addMerchantMessage({ conversation_id, merchant_id, sender, content, meta }) {
  const finalSender = sender || 'staff';
  if (!['staff', 'ai', 'system'].includes(finalSender)) {
    throw new ApiError(400, 'sender 仅允许 staff、ai、system');
  }

  if (!content || !String(content).trim()) {
    throw new ApiError(400, '消息内容不能为空');
  }

  const conversation = await Conversation.findOne({
    where: {
      id: conversation_id,
      merchant_id
    }
  });

  if (!conversation) {
    throw new ApiError(404, '会话不存在或无权访问');
  }

  const transaction = await sequelize.transaction();
  try {
    const message = await Message.create(
      {
        conversation_id,
        sender: finalSender,
        content: String(content).trim(),
        meta: meta || null
      },
      { transaction }
    );

    await touchConversation(conversation_id, transaction);
    await transaction.commit();

    const plainMessage = message.toJSON();
    if (finalSender === 'staff') {
      broadcastConversationEvent(conversation_id, 'staff_message', {
        conversation_id,
        message: plainMessage
      });
    }

    return message;
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function setHumanTakeover({ conversation_id, merchant_id, enabled = true, staff_id = null }) {
  const conversation = await Conversation.findOne({
    where: {
      id: conversation_id,
      merchant_id
    }
  });

  if (!conversation) {
    throw new ApiError(404, '会话不存在或无权访问');
  }

  const updatePayload = {
    is_human_taken_over: Boolean(enabled),
    updated_at: new Date()
  };

  if (enabled && conversation.status === 'active') {
    updatePayload.status = 'handoff';
  }

  await Conversation.update(updatePayload, {
    where: { id: conversation_id }
  });

  broadcastConversationEvent(conversation_id, 'human_takeover_state', {
    conversation_id,
    is_human_taken_over: Boolean(enabled),
    staff_id: staff_id || null
  });

  return getConversationDetailForMerchant(conversation_id, merchant_id);
}

module.exports = {
  createConversation,
  getConversationDetailForUser,
  getConversationDetailForMerchant,
  addCustomerMessage,
  addMerchantMessage,
  setHumanTakeover,
  listConversationsForMerchant
};

// -----------------------------
// Web list helpers
// -----------------------------

async function listConversationsForMerchant({
  merchant_id,
  status,
  keyword,
  page = 1,
  page_size = 20
}) {
  const limit = Math.min(Math.max(Number(page_size) || 20, 1), 50);
  const currentPage = Math.max(Number(page) || 1, 1);
  const offset = (currentPage - 1) * limit;

  const where = {
    merchant_id: Number(merchant_id)
  };

  if (status) {
    where.status = status;
  }

  const include = [
    {
      model: User,
      as: 'customer',
      attributes: ['id', 'nickname', 'phone', 'avatar_url']
    }
  ];

  if (keyword && String(keyword).trim()) {
    const kw = String(keyword).trim();
    where[Op.or] = [
      { summary: { [Op.like]: `%${kw}%` } },
      { '$customer.nickname$': { [Op.like]: `%${kw}%` } },
      { '$customer.phone$': { [Op.like]: `%${kw}%` } }
    ];
  }

  const { rows, count } = await Conversation.findAndCountAll({
    where,
    include,
    order: [
      ['updated_at', 'DESC'],
      ['id', 'DESC']
    ],
    limit,
    offset
  });

  const conversations = rows.map((r) => (r && typeof r.toJSON === 'function' ? r.toJSON() : r));
  const ids = conversations.map((c) => c.id);

  if (ids.length === 0) {
    return {
      list: [],
      pagination: {
        page: currentPage,
        page_size: limit,
        total: count,
        total_pages: Math.ceil(count / limit)
      }
    };
  }

  const lastMessages = await sequelize.query(
    `SELECT m.conversation_id, m.id, m.sender, m.content, m.created_at
     FROM messages m
     JOIN (
       SELECT conversation_id, MAX(id) AS max_id
       FROM messages
       WHERE conversation_id IN (:ids)
       GROUP BY conversation_id
     ) t ON m.id = t.max_id`,
    {
      replacements: { ids },
      type: QueryTypes.SELECT
    }
  );

  const lastQuotes = await sequelize.query(
    `SELECT q.conversation_id, q.id AS quote_id, q.status AS quote_status, q.total_amount
     FROM quotes q
     JOIN (
       SELECT conversation_id, MAX(id) AS max_id
       FROM quotes
       WHERE conversation_id IN (:ids)
       GROUP BY conversation_id
     ) t ON q.id = t.max_id`,
    {
      replacements: { ids },
      type: QueryTypes.SELECT
    }
  );

  const lastTickets = await sequelize.query(
    `SELECT t.conversation_id, t.id AS ticket_id, t.status AS ticket_status
     FROM tickets t
     JOIN (
       SELECT conversation_id, MAX(id) AS max_id
       FROM tickets
       WHERE conversation_id IN (:ids)
       GROUP BY conversation_id
     ) x ON t.id = x.max_id`,
    {
      replacements: { ids },
      type: QueryTypes.SELECT
    }
  );

  const msgMap = new Map(lastMessages.map((m) => [Number(m.conversation_id), m]));
  const quoteMap = new Map(lastQuotes.map((q) => [Number(q.conversation_id), q]));
  const ticketMap = new Map(lastTickets.map((t) => [Number(t.conversation_id), t]));

  const list = conversations.map((c) => {
    const last_message = msgMap.get(Number(c.id)) || null;
    const latest_quote = quoteMap.get(Number(c.id)) || null;
    const latest_ticket = ticketMap.get(Number(c.id)) || null;
    return {
      ...c,
      last_message,
      latest_quote,
      latest_ticket
    };
  });

  return {
    list,
    pagination: {
      page: currentPage,
      page_size: limit,
      total: count,
      total_pages: Math.ceil(count / limit)
    }
  };
}
