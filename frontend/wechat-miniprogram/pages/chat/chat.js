const { request } = require('../../utils/request');
const { requestSse } = require('../../utils/sse');
const {
  getSession,
  getLastConversationId,
  setLastConversationId,
  getChatDraft,
  clearChatDraft,
  setLastQuoteId,
  getLastQuoteId,
  clearLastConversationId,
} = require('../../utils/auth');

function formatSpec(spec) {
  if (!spec) return '-';
  return Object.keys(spec)
    .map((key) => `${key}: ${spec[key]}`)
    .join(' / ');
}

function formatTime(value) {
  if (!value) return '';
  const str = String(value);
  if (str.length >= 16) return str.slice(5, 16).replace('T', ' ');
  return str;
}

function senderLabel(sender) {
  switch (sender) {
    case 'user':
      return '我';
    case 'ai':
      return 'AI';
    case 'staff':
      return '顾问';
    case 'system':
      return '系统';
    default:
      return sender || '消息';
  }
}

function senderAvatar(sender) {
  switch (sender) {
    case 'user':
      return '我';
    case 'ai':
      return 'AI';
    case 'staff':
      return '顾';
    case 'system':
      return '系';
    default:
      return '讯';
  }
}

function mapQuoteStatus(status) {
  switch (status) {
    case 'draft':
      return '待审核';
    case 'sent':
      return '已发送';
    case 'accepted':
      return '已确认';
    case 'rejected':
      return '已取消';
    default:
      return status || '处理中';
  }
}

function mapMessage(item) {
  const sender = item.sender || 'system';
  return {
    ...item,
    sender,
    senderLabel: senderLabel(sender),
    senderAvatar: senderAvatar(sender),
    shortTime: formatTime(item.created_at),
    bubbleClass: sender === 'user' ? 'bubble-user' : sender === 'ai' ? 'bubble-ai' : sender === 'staff' ? 'bubble-staff' : 'bubble-system',
    rowClass: sender === 'user' ? 'row-user' : 'row-ai',
  };
}

function mapConversation(conversation) {
  return {
    ...conversation,
    messages: (conversation.messages || []).map(mapMessage),
  };
}

function mapQuote(quote) {
  if (!quote) return null;
  return {
    ...quote,
    statusText: mapQuoteStatus(quote.status),
    items: (quote.items || []).map((item) => ({
      ...item,
      specText: formatSpec(item.sku && item.sku.spec),
    })),
  };
}

function buildLocalMessage(sender, content) {
  return mapMessage({
    id: `${sender}_${Date.now()}_${Math.floor(Math.random() * 10000)}`,
    sender,
    content,
    meta: {},
    created_at: new Date().toISOString(),
  });
}

Page({
  data: {
    conversationId: '',
    draftMessage: '',
    messages: [],
    conversation: null,
    loading: false,
    sending: false,
    streaming: false,
    streamAiMessageId: '',
    errorMessage: '',
    latestQuote: null,
  },

  onShow() {
    const session = getSession();
    if (!session) {
      wx.reLaunch({ url: '/pages/login/login' });
      return;
    }

    const draft = getChatDraft();
    const lastConversationId = getLastConversationId();

    this.setData({
      draftMessage: draft || this.data.draftMessage,
      conversationId: lastConversationId || this.data.conversationId,
    });

    if (this.data.conversationId) {
      this.refreshMessages();
    }
  },

  onDraftInput(e) {
    this.setData({ draftMessage: e.detail.value });
  },

  showAiToastIfNeeded(aiFlow) {
    const ticketId = aiFlow && aiFlow.ticket && aiFlow.ticket.id;
    if (ticketId) {
      wx.showToast({
        title: `已转人工 #${ticketId}`,
        icon: 'none',
      });
    }
  },

  appendMessage(message) {
    this.setData({
      messages: [...this.data.messages, message],
    });
  },

  ensureStreamAiMessage() {
    let messageId = this.data.streamAiMessageId;
    const messages = this.data.messages.slice();

    if (!messageId) {
      const message = buildLocalMessage('ai', '');
      message.streaming = true;
      messageId = message.id;
      messages.push(message);
    }

    this.setData({
      messages,
      streamAiMessageId: messageId,
      streaming: true,
    });
    return messageId;
  },

  appendStreamDelta(content) {
    if (!content) return;
    const messageId = this.ensureStreamAiMessage();
    const messages = this.data.messages.map((message) => {
      if (message.id !== messageId) {
        return message;
      }
      return {
        ...message,
        content: `${message.content || ''}${content}`,
        streaming: true,
      };
    });

    this.setData({ messages });
  },

  applyPersistedAiFlow(payload) {
    if (!payload) return;

    const latestQuote = mapQuote(payload.ai_draft_quote || null);
    if (latestQuote && latestQuote.id) {
      setLastQuoteId(latestQuote.id);
    }

    const aiMessage = payload.ai_message ? mapMessage(payload.ai_message) : null;
    const messageId = this.data.streamAiMessageId;
    let messages = this.data.messages.map((message) => (
      aiMessage && message.id === messageId ? aiMessage : message
    ));

    if (aiMessage && !messages.some((message) => Number(message.id) === Number(aiMessage.id))) {
      messages.push(aiMessage);
    }

    this.setData({
      messages,
      latestQuote: latestQuote || this.data.latestQuote,
      streaming: false,
      streamAiMessageId: '',
    });

    this.showAiToastIfNeeded(payload);
  },

  handleStreamEvent(event, payload) {
    if (event === 'delta') {
      this.appendStreamDelta(payload && payload.content);
      return;
    }

    if (event === 'persisted') {
      this.applyPersistedAiFlow(payload);
      return;
    }

    if (event === 'error') {
      const message = (payload && payload.error) || (payload && payload.message) || 'AI 回复生成失败，请稍后再试';
      this.setData({ errorMessage: message, streaming: false, streamAiMessageId: '' });
      wx.showToast({ title: message, icon: 'none' });
    }
  },

  removeStreamPlaceholder() {
    const messageId = this.data.streamAiMessageId;
    if (!messageId) return;

    this.setData({
      messages: this.data.messages.filter((message) => message.id !== messageId),
      streaming: false,
      streamAiMessageId: '',
    });
  },

  applyConversationResponse(payload) {
    const conversation = mapConversation(payload);
    const aiFlow = payload.ai_flow || null;
    const latestQuote = mapQuote((aiFlow && aiFlow.ai_draft_quote) || payload.latest_quote || null);

    if (latestQuote && latestQuote.id) {
      setLastQuoteId(latestQuote.id);
    }

    this.setData({
      conversationId: conversation.id,
      conversation,
      messages: conversation.messages || [],
      draftMessage: '',
      latestQuote,
    });
    setLastConversationId(conversation.id);
    clearChatDraft();
    this.showAiToastIfNeeded(aiFlow);
  },

  async sendMessage() {
    const session = getSession();
    if (!session) return;

    const content = this.data.draftMessage.trim();
    if (!content) {
      wx.showToast({ title: '请输入内容', icon: 'none' });
      return;
    }

    try {
      this.setData({ sending: true, errorMessage: '', draftMessage: '' });
      clearChatDraft();

      let conversationId = this.data.conversationId;
      if (!this.data.conversationId) {
        const createResponse = await request({
          url: '/mp/conversations',
          method: 'POST',
          data: {
            merchant_id: session.merchantId,
            summary: null,
          },
        });

        conversationId = createResponse.data.id;
        setLastConversationId(conversationId);
        this.setData({
          conversationId,
          conversation: mapConversation(createResponse.data),
        });
      }

      this.appendMessage(buildLocalMessage('user', content));
      this.ensureStreamAiMessage();

      try {
        await requestSse({
          url: `/mp/conversations/${conversationId}/messages/stream`,
          method: 'POST',
          data: {
            content,
            meta: {
              lang: 'zh',
              source: 'mini_program',
            },
          },
          onEvent: (event, payload) => this.handleStreamEvent(event, payload),
        });
      } catch (streamError) {
        this.removeStreamPlaceholder();
        const response = await request({
          url: `/mp/conversations/${conversationId}/messages`,
          method: 'POST',
          data: {
            content,
            meta: {
              lang: 'zh',
              source: 'mini_program',
            },
          },
        });
        this.applyConversationResponse(response.data);
      }

      await this.refreshMessages();
    } catch (error) {
      this.setData({ errorMessage: error.message });
      if (String(error.message || '').includes('404')) {
        clearLastConversationId();
        this.setData({ conversationId: '', messages: [], conversation: null, latestQuote: null });
      }
    } finally {
      this.setData({ sending: false, streaming: false, streamAiMessageId: '' });
    }
  },

  async refreshMessages() {
    if (!this.data.conversationId) return;

    try {
      this.setData({ loading: true, errorMessage: '' });
      const response = await request({
        url: `/mp/conversations/${this.data.conversationId}`,
        method: 'GET',
      });

      const conversation = mapConversation(response.data);
      const latestQuote = mapQuote(response.data.latest_quote || null);
      if (latestQuote && latestQuote.id) {
        setLastQuoteId(latestQuote.id);
      }

      setLastConversationId(conversation.id);
      this.setData({
        conversation,
        messages: conversation.messages || [],
        latestQuote,
      });
    } catch (error) {
      this.setData({ errorMessage: error.message });
      if (String(error.message || '').includes('404')) {
        clearLastConversationId();
        this.setData({ conversationId: '', messages: [], conversation: null, latestQuote: null });
      }
    } finally {
      this.setData({ loading: false });
    }
  },

  openLatestQuote() {
    const quoteId = (this.data.latestQuote && this.data.latestQuote.id) || getLastQuoteId();
    if (!quoteId) {
      wx.showToast({ title: '暂无报价单', icon: 'none' });
      return;
    }
    wx.navigateTo({ url: `/pages/quotes/quotes?quoteId=${quoteId}` });
  },
});
