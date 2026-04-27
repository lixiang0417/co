const axios = require('axios');
const { StringDecoder } = require('string_decoder');
const { Op } = require('sequelize');
const config = require('../config/env');
const ApiError = require('../utils/ApiError');
const {
  sequelize,
  Conversation,
  Message,
  Ticket,
  User
} = require('../models');
const quoteService = require('./quote.service');

const http = axios.create({
  baseURL: config.ai.baseUrl,
  timeout: config.ai.timeout
});

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function chunkText(text, size = 8) {
  const value = String(text || '');
  const chunks = [];
  for (let index = 0; index < value.length; index += size) {
    chunks.push(value.slice(index, index + size));
  }
  return chunks.length ? chunks : [''];
}

function isAiEnabled() {
  return Boolean(config.ai.enabled && config.ai.baseUrl);
}

async function callAiService(path, data) {
  if (!isAiEnabled()) {
    throw new ApiError(503, 'AI 服务未启用');
  }

  try {
    const response = await http.post(path, data);
    return response.data;
  } catch (error) {
    const message =
      error?.response?.data?.detail ||
      error?.response?.data?.message ||
      error?.message ||
      'AI 服务调用失败';
    throw new ApiError(502, message);
  }
}

async function ensureConversationForMerchant(conversation_id, merchant_id) {
  const conversation = await Conversation.findOne({
    where: {
      id: conversation_id,
      merchant_id
    }
  });

  if (!conversation) {
    throw new ApiError(404, '会话不存在或不属于当前商家');
  }

  return conversation;
}

async function requestConversationReply(conversation_id) {
  return callAiService('/api/ai/reply', { conversation_id });
}

function parseSseFrame(frame) {
  const lines = String(frame || '').split(/\r?\n/);
  let event = 'message';
  const dataLines = [];

  for (const line of lines) {
    if (line.startsWith('event:')) {
      event = line.slice(6).trim() || 'message';
    } else if (line.startsWith('data:')) {
      dataLines.push(line.slice(5).trimStart());
    }
  }

  let data = {};
  const raw = dataLines.join('\n');
  if (raw) {
    try {
      data = JSON.parse(raw);
    } catch (error) {
      data = { raw };
    }
  }

  return { event, data };
}

async function requestConversationReplyStream(conversation_id, onEvent) {
  if (!isAiEnabled()) {
    throw new ApiError(503, 'AI service is disabled');
  }

  const response = await http.post(
    '/api/ai/reply/stream',
    { conversation_id },
    {
      responseType: 'stream',
      timeout: config.ai.timeout + 30000
    }
  );

  let buffer = '';
  let finalResult = null;
  let streamError = null;
  const decoder = new StringDecoder('utf8');

  for await (const chunk of response.data) {
    buffer += decoder.write(Buffer.from(chunk));
    let boundaryIndex = buffer.indexOf('\n\n');

    while (boundaryIndex >= 0) {
      const frame = buffer.slice(0, boundaryIndex);
      buffer = buffer.slice(boundaryIndex + 2);
      const parsed = parseSseFrame(frame);

      if (parsed.event === 'final') {
        finalResult = parsed.data;
      } else if (parsed.event === 'error') {
        streamError = parsed.data;
      }

      if (typeof onEvent === 'function') {
        await onEvent(parsed.event, parsed.data);
      }

      boundaryIndex = buffer.indexOf('\n\n');
    }
  }

  buffer += decoder.end();
  let remainingBoundaryIndex = buffer.indexOf('\n\n');
  while (remainingBoundaryIndex >= 0) {
    const frame = buffer.slice(0, remainingBoundaryIndex);
    buffer = buffer.slice(remainingBoundaryIndex + 2);
    const parsed = parseSseFrame(frame);

    if (parsed.event === 'final') {
      finalResult = parsed.data;
    } else if (parsed.event === 'error') {
      streamError = parsed.data;
    }

    if (typeof onEvent === 'function') {
      await onEvent(parsed.event, parsed.data);
    }

    remainingBoundaryIndex = buffer.indexOf('\n\n');
  }

  if (streamError && !finalResult) {
    throw new ApiError(502, streamError.message || 'AI stream failed');
  }

  if (!finalResult) {
    throw new ApiError(502, 'AI stream returned no final payload');
  }

  return finalResult;
}

async function requestQuoteSuggestion({ merchant_id, conversation_id, ticket_id, user_id, budget, top_k }) {
  return callAiService('/api/ai/quote-suggestion', {
    merchant_id,
    conversation_id,
    ticket_id,
    user_id,
    budget,
    top_k
  });
}

async function requestKbReindex({ merchant_id, reset = false }) {
  return callAiService('/api/kb/reindex', { merchant_id, reset });
}

function normalizeAiMeta(aiResult) {
  return {
    source: 'python_ai_service',
    provider: aiResult.provider,
    model: aiResult.model,
    intent: aiResult.intent,
    confidence: aiResult.confidence,
    should_handoff: aiResult.should_handoff,
    handoff_reason: aiResult.handoff_reason,
    recommended_items: aiResult.recommended_items || [],
    references: aiResult.references || [],
    usage: aiResult.usage || {},
    latency_ms: aiResult.latency_ms || null
  };
}

async function persistAiReply({ conversation_id, aiResult, autoCreateTicket = true }) {
  const conversation = await Conversation.findByPk(conversation_id);
  if (!conversation) {
    throw new ApiError(404, '会话不存在');
  }

  const transaction = await sequelize.transaction();
  try {
    let aiMessage = null;
    if (aiResult.assistant_reply && String(aiResult.assistant_reply).trim()) {
      aiMessage = await Message.create(
        {
          conversation_id,
          sender: 'ai',
          content: String(aiResult.assistant_reply).trim(),
          meta: normalizeAiMeta(aiResult)
        },
        { transaction }
      );
    }

    const updatePayload = {
      updated_at: new Date()
    };

    if (aiResult.summary) {
      updatePayload.summary = String(aiResult.summary).trim();
    }

    if (aiResult.should_handoff) {
      updatePayload.status = 'handoff';
    }

    await Conversation.update(updatePayload, {
      where: { id: conversation_id },
      transaction
    });

    let ticket = null;
    if (autoCreateTicket && aiResult.should_handoff) {
      ticket = await Ticket.findOne({
        where: {
          conversation_id,
          status: {
            [Op.in]: ['open', 'in_progress']
          }
        },
        transaction
      });

      if (!ticket) {
        ticket = await Ticket.create(
          {
            conversation_id,
            merchant_id: conversation.merchant_id,
            assigned_to: null,
            status: 'open',
            reason: aiResult.handoff_reason || 'AI 判断需要人工接手',
            payload: {
              source: 'python_ai_service',
              ai_result: aiResult,
              summary: aiResult.summary || conversation.summary || null
            }
          },
          { transaction }
        );
      }
    }

    await transaction.commit();

    return {
      ai_message: aiMessage ? aiMessage.toJSON() : null,
      ticket: ticket ? ticket.toJSON() : null
    };
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function maybeBuildDraftQuote(conversation_id, conversation, replyResult) {
  try {
    const directItems = (replyResult.recommended_items || [])
      .map((item) => ({
        sku_id: Number(item.sku_id),
        quantity: Math.max(Number(item.quantity || 1), 1)
      }))
      .filter((item) => item.sku_id);

    if (directItems.length) {
      const aiDraftQuote = await quoteService.upsertDraftQuoteFromAi({
        merchant_id: conversation.merchant_id,
        user_id: conversation.user_id,
        conversation_id,
        remark: 'AI 已根据对话推荐直接生成初步报价草稿，待商家人工审核。',
        items: directItems
      });

      return {
        quote_suggestion: {
          summary: 'AI 已根据会话推荐生成初步报价草稿',
          remark: '当前报价草稿直接来自 AI 推荐 SKU，实际价格与安装条件以人工审核为准。',
          items: directItems
        },
        ai_draft_quote: aiDraftQuote,
        merged_recommended_items: replyResult.recommended_items
      };
    }

    const quoteSuggestion = await requestQuoteSuggestion({
      merchant_id: conversation.merchant_id,
      conversation_id,
      user_id: conversation.user_id,
      budget: null,
      top_k: 4
    });

    const aiDraftQuote = await quoteService.upsertDraftQuoteFromAi({
      merchant_id: conversation.merchant_id,
      user_id: conversation.user_id,
      conversation_id,
      remark: quoteSuggestion.remark || 'AI 根据会话生成的初步报价清单，待商家人工审核。',
      items: (quoteSuggestion.items || []).map((item) => ({
        sku_id: Number(item.sku_id),
        quantity: Number(item.quantity || 1)
      }))
    });

    return {
      quote_suggestion: quoteSuggestion,
      ai_draft_quote: aiDraftQuote,
      merged_recommended_items: quoteSuggestion.items?.length ? quoteSuggestion.items : replyResult.recommended_items
    };
  } catch (error) {
    return {
      quote_suggestion_error: error.message || 'AI 初步报价清单生成失败',
      ai_draft_quote: null
    };
  }
}

async function safeAutoReplyForConversation(conversation_id) {
  try {
    const conversation = await Conversation.findByPk(conversation_id);
    if (!conversation) {
      throw new ApiError(404, '会话不存在');
    }

    const aiResult = await requestConversationReply(conversation_id);
    const persisted = await persistAiReply({
      conversation_id,
      aiResult,
      autoCreateTicket: config.ai.autoCreateTicket
    });

    const draftInfo = await maybeBuildDraftQuote(conversation_id, conversation, aiResult);

    return {
      ok: true,
      suggestion: {
        ...aiResult,
        recommended_items: draftInfo.merged_recommended_items || aiResult.recommended_items || []
      },
      quote_suggestion: draftInfo.quote_suggestion || null,
      ai_draft_quote: draftInfo.ai_draft_quote || null,
      quote_suggestion_error: draftInfo.quote_suggestion_error || null,
      ...persisted
    };
  } catch (error) {
    return {
      ok: false,
      error: error.message || 'AI 自动回复失败'
    };
  }
}

async function streamAutoReplyForConversation({ conversation_id, onEvent }) {
  try {
    const conversation = await Conversation.findByPk(conversation_id);
    if (!conversation) {
      throw new ApiError(404, 'Conversation not found');
    }

    let aiResult = null;
    try {
      aiResult = await requestConversationReplyStream(conversation_id, async (event, payload) => {
        if (event !== 'done' && typeof onEvent === 'function') {
          await onEvent(event, payload);
        }
      });
    } catch (error) {
      aiResult = await requestConversationReply(conversation_id);
      for (const content of chunkText(aiResult.assistant_reply)) {
        if (typeof onEvent === 'function') {
          await onEvent('delta', { content });
        }
        await sleep(20);
      }
      if (typeof onEvent === 'function') {
        await onEvent('final', aiResult);
      }
    }

    const persisted = await persistAiReply({
      conversation_id,
      aiResult,
      autoCreateTicket: config.ai.autoCreateTicket
    });

    const draftInfo = await maybeBuildDraftQuote(conversation_id, conversation, aiResult);
    const payload = {
      ok: true,
      suggestion: {
        ...aiResult,
        recommended_items: draftInfo.merged_recommended_items || aiResult.recommended_items || []
      },
      quote_suggestion: draftInfo.quote_suggestion || null,
      ai_draft_quote: draftInfo.ai_draft_quote || null,
      quote_suggestion_error: draftInfo.quote_suggestion_error || null,
      ...persisted
    };

    if (typeof onEvent === 'function') {
      await onEvent('persisted', payload);
    }

    return payload;
  } catch (error) {
    const payload = {
      ok: false,
      error: error.message || 'AI stream reply failed'
    };
    if (typeof onEvent === 'function') {
      await onEvent('error', payload);
    }
    return payload;
  }
}

async function generateWebReplySuggestion({ conversation_id, merchant_id, save_as_message }) {
  const conversation = await ensureConversationForMerchant(conversation_id, merchant_id);
  const aiResult = await requestConversationReply(conversation_id);

  if (!save_as_message) {
    const draftInfo = await maybeBuildDraftQuote(conversation_id, conversation, aiResult);
    return {
      suggestion: {
        ...aiResult,
        recommended_items: draftInfo.merged_recommended_items || aiResult.recommended_items || []
      },
      quote_suggestion: draftInfo.quote_suggestion || null,
      ai_draft_quote: draftInfo.ai_draft_quote || null,
      quote_suggestion_error: draftInfo.quote_suggestion_error || null,
      saved: false,
      ai_message: null,
      ticket: null
    };
  }

  const persisted = await persistAiReply({
    conversation_id,
    aiResult,
    autoCreateTicket: config.ai.autoCreateTicket
  });
  const draftInfo = await maybeBuildDraftQuote(conversation_id, conversation, aiResult);

  return {
    suggestion: {
      ...aiResult,
      recommended_items: draftInfo.merged_recommended_items || aiResult.recommended_items || []
    },
    quote_suggestion: draftInfo.quote_suggestion || null,
    ai_draft_quote: draftInfo.ai_draft_quote || null,
    quote_suggestion_error: draftInfo.quote_suggestion_error || null,
    saved: true,
    ...persisted
  };
}

async function generateWebQuoteSuggestion({ merchant_id, conversation_id, ticket_id, user_id, budget, top_k }) {
  if (conversation_id) {
    await ensureConversationForMerchant(conversation_id, merchant_id);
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

  if (user_id) {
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
  }

  return requestQuoteSuggestion({
    merchant_id,
    conversation_id,
    ticket_id,
    user_id,
    budget,
    top_k
  });
}

module.exports = {
  isAiEnabled,
  requestConversationReply,
  requestConversationReplyStream,
  requestQuoteSuggestion,
  requestKbReindex,
  safeAutoReplyForConversation,
  streamAutoReplyForConversation,
  generateWebReplySuggestion,
  generateWebQuoteSuggestion
};
