const { request } = require('../../utils/request');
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
    items: (quote.items || []).map((item) => ({
      ...item,
      specText: formatSpec(item.sku && item.sku.spec),
    })),
  };
}

Page({
  data: {
    conversationId: '',
    draftMessage: '',
    messages: [],
    conversation: null,
    loading: false,
    sending: false,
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

    if (!this.data.draftMessage.trim()) {
      wx.showToast({ title: '请输入内容', icon: 'none' });
      return;
    }

    try {
      this.setData({ sending: true, errorMessage: '' });

      if (!this.data.conversationId) {
        const createResponse = await request({
          url: '/mp/conversations',
          method: 'POST',
          data: {
            merchant_id: session.merchantId,
            summary: null,
            first_message: this.data.draftMessage,
            first_meta: {
              lang: 'zh',
              source: 'mini_program',
            },
          },
        });

        this.applyConversationResponse(createResponse.data);
        return;
      }

      const response = await request({
        url: `/mp/conversations/${this.data.conversationId}/messages`,
        method: 'POST',
        data: {
          content: this.data.draftMessage,
          meta: {
            lang: 'zh',
            source: 'mini_program',
          },
        },
      });

      this.applyConversationResponse(response.data);
    } catch (error) {
      this.setData({ errorMessage: error.message });
      if (String(error.message || '').includes('404')) {
        clearLastConversationId();
        this.setData({ conversationId: '', messages: [], conversation: null, latestQuote: null });
      }
    } finally {
      this.setData({ sending: false });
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
