const ApiError = require('../utils/ApiError');
const {
  sequelize,
  Merchant,
  User,
  Product,
  ProductImage,
  Brand,
  Category,
  Sku,
  Conversation,
  Ticket,
  Quote,
  QuoteItem
} = require('../models');

function toMoney(value) {
  return Number(Number(value).toFixed(2));
}

function buildPagination(page, page_size) {
  const current = Math.max(Number(page) || 1, 1);
  const size = Math.min(Math.max(Number(page_size) || 10, 1), 50);
  return {
    current,
    size,
    offset: (current - 1) * size
  };
}

async function findQuoteDetail(where) {
  return Quote.findOne({
    where,
    include: [
      {
        model: Merchant,
        as: 'merchant',
        attributes: ['id', 'name', 'contact_name', 'contact_phone']
      },
      {
        model: User,
        as: 'customer',
        attributes: ['id', 'nickname', 'phone', 'wechat_openid']
      },
      {
        model: QuoteItem,
        as: 'items',
        attributes: ['id', 'sku_id', 'quantity', 'unit_price', 'line_amount', 'created_at'],
        separate: true,
        order: [['id', 'ASC']],
        include: [
          {
            model: Sku,
            as: 'sku',
            attributes: ['id', 'sku_code', 'spec', 'price', 'stock'],
            include: [
              {
                model: Product,
                as: 'product',
                attributes: ['id', 'name', 'model', 'merchant_id'],
                include: [
                  { model: Brand, as: 'brand', attributes: ['id', 'name'] },
                  { model: Category, as: 'category', attributes: ['id', 'name', 'parent_id'] },
                  { model: ProductImage, as: 'images', attributes: ['id', 'url', 'sort_no'] }
                ]
              }
            ]
          }
        ]
      }
    ]
  });
}

async function getQuoteDetail(quote_id, merchant_id) {
  const where = { id: quote_id };
  if (merchant_id) {
    where.merchant_id = merchant_id;
  }

  const quote = await findQuoteDetail(where);
  if (!quote) {
    throw new ApiError(404, '报价单不存在');
  }

  return quote;
}

async function getCustomerQuoteDetail(quote_id, user_id) {
  const quote = await findQuoteDetail({
    id: quote_id,
    user_id
  });

  if (!quote) {
    throw new ApiError(404, '报价单不存在或无权访问');
  }

  return quote;
}

async function listCustomerQuotes({ user_id, merchant_id, page, page_size }) {
  const { current, size, offset } = buildPagination(page, page_size);
  const where = { user_id };

  if (merchant_id) {
    where.merchant_id = Number(merchant_id);
  }

  const result = await Quote.findAndCountAll({
    where,
    include: [
      {
        model: Merchant,
        as: 'merchant',
        attributes: ['id', 'name', 'contact_name', 'contact_phone']
      }
    ],
    order: [['id', 'DESC']],
    limit: size,
    offset
  });

  return {
    list: result.rows,
    pagination: {
      page: current,
      page_size: size,
      total: result.count,
      total_pages: Math.ceil(result.count / size)
    }
  };
}

async function listQuotesForMerchant({ merchant_id, status, page, page_size }) {
  const pagination = buildPagination(page, page_size);
  const where = {
    merchant_id: Number(merchant_id)
  };
  if (status) {
    where.status = status;
  }

  const { count, rows } = await Quote.findAndCountAll({
    where,
    include: [
      { model: User, as: 'customer', attributes: ['id', 'nickname', 'phone'] },
      { model: Conversation, as: 'conversation', attributes: ['id', 'status'] },
      { model: Ticket, as: 'ticket', attributes: ['id', 'status'] }
    ],
    order: [
      ['updated_at', 'DESC'],
      ['id', 'DESC']
    ],
    limit: pagination.size,
    offset: pagination.offset
  });

  return {
    list: rows.map((r) => (r && typeof r.toJSON === 'function' ? r.toJSON() : r)),
    pagination: {
      page: pagination.current,
      page_size: pagination.size,
      total: count,
      total_pages: Math.ceil(count / pagination.size)
    }
  };
}

async function buildQuoteItemsForMerchant(merchant_id, items) {
  if (!Array.isArray(items) || items.length === 0) {
    throw new ApiError(400, 'items 至少需要一项');
  }

  const skuIds = [...new Set(items.map((item) => Number(item.sku_id)).filter(Boolean))];
  const skuList = await Sku.findAll({
    where: {
      id: skuIds,
      status: 1
    },
    include: [
      {
        model: Product,
        as: 'product',
        attributes: ['id', 'name', 'model', 'merchant_id'],
        required: true,
        where: {
          merchant_id
        }
      }
    ]
  });

  if (skuList.length !== skuIds.length) {
    throw new ApiError(400, '存在无效 sku_id，或 SKU 不属于当前商家');
  }

  const skuMap = new Map(skuList.map((sku) => [Number(sku.id), sku]));

  return items.map((item) => {
    const sku = skuMap.get(Number(item.sku_id));
    if (!sku) {
      throw new ApiError(400, `sku_id=${item.sku_id} 无效`);
    }

    const quantity = Math.max(Number(item.quantity) || 1, 1);
    const unit_price = item.unit_price !== undefined && item.unit_price !== null
      ? toMoney(item.unit_price)
      : toMoney(sku.price);
    const line_amount = toMoney(unit_price * quantity);

    return {
      sku_id: Number(item.sku_id),
      quantity,
      unit_price,
      line_amount
    };
  });
}

async function validateQuoteContext({ merchant_id, user_id, conversation_id, ticket_id }) {
  const customer = await User.findOne({
    where: {
      id: user_id,
      role: 'customer',
      status: 1
    }
  });

  if (!customer) {
    throw new ApiError(404, '客户不存在');
  }

  if (conversation_id) {
    const conversation = await Conversation.findOne({
      where: {
        id: conversation_id,
        merchant_id,
        user_id
      }
    });

    if (!conversation) {
      throw new ApiError(404, 'conversation_id 不存在或与商家/客户不匹配');
    }
  }

  if (ticket_id) {
    const ticket = await Ticket.findOne({
      where: {
        id: ticket_id,
        merchant_id
      }
    });

    if (!ticket) {
      throw new ApiError(404, 'ticket_id 不存在或不属于当前商家');
    }
  }

  return customer;
}

async function createQuoteRecord({
  merchant_id,
  user_id,
  conversation_id,
  ticket_id,
  status,
  remark,
  items,
  transaction
}) {
  const quoteItems = await buildQuoteItemsForMerchant(merchant_id, items);
  const total_amount = toMoney(
    quoteItems.reduce((sum, item) => sum + Number(item.line_amount), 0)
  );

  const quote = await Quote.create(
    {
      merchant_id,
      user_id,
      conversation_id: conversation_id || null,
      ticket_id: ticket_id || null,
      status: status || 'sent',
      total_amount,
      remark: remark || null
    },
    { transaction }
  );

  await QuoteItem.bulkCreate(
    quoteItems.map((item) => ({
      quote_id: quote.id,
      ...item
    })),
    { transaction }
  );

  return quote;
}

async function generateQuote({
  merchant_id,
  user_id,
  conversation_id,
  ticket_id,
  status,
  remark,
  items
}) {
  await validateQuoteContext({ merchant_id, user_id, conversation_id, ticket_id });

  const transaction = await sequelize.transaction();
  try {
    const quote = await createQuoteRecord({
      merchant_id,
      user_id,
      conversation_id,
      ticket_id,
      status,
      remark,
      items,
      transaction
    });

    if (ticket_id) {
      await Ticket.update(
        {
          status: 'in_progress',
          updated_at: new Date()
        },
        {
          where: { id: ticket_id },
          transaction
        }
      );
    }

    await transaction.commit();
    return getQuoteDetail(quote.id, merchant_id);
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function updateQuote({
  quote_id,
  merchant_id,
  status,
  remark,
  items
}) {
  const quote = await Quote.findOne({
    where: {
      id: quote_id,
      merchant_id
    }
  });

  if (!quote) {
    throw new ApiError(404, '报价单不存在');
  }

  const transaction = await sequelize.transaction();
  try {
    let total_amount = Number(quote.total_amount || 0);

    if (Array.isArray(items) && items.length) {
      const quoteItems = await buildQuoteItemsForMerchant(merchant_id, items);
      total_amount = toMoney(
        quoteItems.reduce((sum, item) => sum + Number(item.line_amount), 0)
      );

      await QuoteItem.destroy({
        where: { quote_id: quote.id },
        transaction
      });

      await QuoteItem.bulkCreate(
        quoteItems.map((item) => ({
          quote_id: quote.id,
          ...item
        })),
        { transaction }
      );
    }

    await Quote.update(
      {
        status: status || quote.status,
        remark: remark !== undefined ? (remark || null) : quote.remark,
        total_amount,
        updated_at: new Date()
      },
      {
        where: { id: quote.id },
        transaction
      }
    );

    await transaction.commit();
    return getQuoteDetail(quote.id, merchant_id);
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function getLatestConversationQuote({ conversation_id, merchant_id, user_id = null }) {
  const where = {
    conversation_id: Number(conversation_id)
  };

  if (merchant_id) {
    where.merchant_id = Number(merchant_id);
  }

  if (user_id) {
    where.user_id = Number(user_id);
  }

  const quote = await Quote.findOne({
    where,
    order: [['id', 'DESC']]
  });

  if (!quote) {
    return null;
  }

  return findQuoteDetail({ id: quote.id });
}

async function upsertDraftQuoteFromAi({
  merchant_id,
  user_id,
  conversation_id,
  remark,
  items,
  status = 'draft'
}) {
  if (!Array.isArray(items) || items.length === 0) {
    return null;
  }

  await validateQuoteContext({ merchant_id, user_id, conversation_id, ticket_id: null });
  const quoteItems = await buildQuoteItemsForMerchant(merchant_id, items);
  const total_amount = toMoney(
    quoteItems.reduce((sum, item) => sum + Number(item.line_amount), 0)
  );

  const transaction = await sequelize.transaction();
  try {
    let quote = await Quote.findOne({
      where: {
        merchant_id,
        user_id,
        conversation_id,
        status: 'draft'
      },
      order: [['id', 'DESC']],
      transaction,
      lock: transaction.LOCK.UPDATE
    });

    if (!quote) {
      quote = await Quote.create(
        {
          merchant_id,
          user_id,
          conversation_id,
          status,
          total_amount,
          remark: remark || 'AI 根据会话生成的初步报价清单，待商家人工审核。'
        },
        { transaction }
      );
    } else {
      await Quote.update(
        {
          status,
          total_amount,
          remark: remark || quote.remark,
          updated_at: new Date()
        },
        {
          where: { id: quote.id },
          transaction
        }
      );

      await QuoteItem.destroy({
        where: { quote_id: quote.id },
        transaction
      });
    }

    await QuoteItem.bulkCreate(
      quoteItems.map((item) => ({
        quote_id: quote.id,
        ...item
      })),
      { transaction }
    );

    await transaction.commit();
    return getQuoteDetail(quote.id, merchant_id);
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function generateIntentQuoteFromMiniProgram({
  user_id,
  conversation_id,
  remark,
  items
}) {
  const conversation = await Conversation.findOne({
    where: {
      id: Number(conversation_id),
      user_id: Number(user_id)
    }
  });

  if (!conversation) {
    throw new ApiError(404, '会话不存在或无权访问');
  }

  const normalizedItems = (Array.isArray(items) ? items : [])
    .map((item) => ({
      sku_id: Number(item.sku_id || item.id),
      quantity: Math.max(Number(item.quantity || 1), 1)
    }))
    .filter((item) => item.sku_id);

  if (!normalizedItems.length) {
    throw new ApiError(400, '意向报价至少需要一个有效商品');
  }

  return upsertDraftQuoteFromAi({
    merchant_id: Number(conversation.merchant_id),
    user_id: Number(conversation.user_id),
    conversation_id: Number(conversation.id),
    remark: remark || '客户根据 AI 推荐卡片一键生成的意向报价，待商家人工审核。',
    items: normalizedItems,
    status: 'draft'
  });
}

module.exports = {
  generateQuote,
  updateQuote,
  getQuoteDetail,
  getCustomerQuoteDetail,
  listCustomerQuotes,
  listQuotesForMerchant,
  getLatestConversationQuote,
  upsertDraftQuoteFromAi,
  generateIntentQuoteFromMiniProgram
};
