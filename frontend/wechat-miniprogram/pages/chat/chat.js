const { request } = require('../../utils/request');
const { requestSse } = require('../../utils/sse');
const { PLACEHOLDER_PRODUCT_IMAGE, normalizeImageUrl } = require('../../utils/image');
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

function textHas(text, keywords) {
  const value = String(text || '').toLowerCase();
  return keywords.some((keyword) => value.indexOf(String(keyword).toLowerCase()) >= 0);
}

function inferInstallTip(item) {
  const text = `${item.name || ''} ${item.reason || ''} ${item.sku_code || ''}`;
  if (textHas(text, ['开关', '墙壁开关', 'switch'])) {
    return '安装前需确认零火线类型、底盒深度和原开关位数量。';
  }
  if (textHas(text, ['灯', '照明', '吸顶灯', '筒灯', '灯带', 'light', 'yeelight'])) {
    return '需确认灯具尺寸、回路数量和色温亮度是否匹配使用空间。';
  }
  if (textHas(text, ['人体', '传感器', '感应', 'sensor'])) {
    return '建议提前确认安装高度和感应范围，避免被门帘或柜体遮挡。';
  }
  if (textHas(text, ['网关', 'gateway', 'hub'])) {
    return '网关需放在网络稳定位置，并确认 Zigbee、蓝牙或 Matter 协议兼容。';
  }
  if (textHas(text, ['窗帘', '电机', 'curtain'])) {
    return '需确认窗帘轨道类型、供电位置和左右开合方式。';
  }
  if (textHas(text, ['摄像', 'camera', '门锁', 'lock', '安防'])) {
    return '需确认安装点位、供电方式和家庭隐私区域设置。';
  }
  return '建议由商家结合户型、点位和网络环境进行最终确认。';
}

function normalizeQuoteDataItems(items) {
  if (!Array.isArray(items)) return [];
  return items
    .map((item) => {
      const skuId = Number(item.sku_id || item.id);
      if (!skuId) return null;
      const price = Number(item.price || 0);
      const quantity = Math.max(Number(item.quantity || 1), 1);
      const lineAmount = Number(item.line_amount || item.lineAmount || (price * quantity) || 0);
      const name = item.name || item.product_name || `SKU ${skuId}`;
      const installTip = item.install_tip || item.installTip || inferInstallTip({ ...item, name });
      const imageUrl = normalizeImageUrl(
        item.image_url
          || item.imageUrl
          || item.cover_url
          || item.coverUrl
          || item.image
          || (item.product && (item.product.image_url || item.product.imageUrl))
          || ''
      );
      return {
        ...item,
        id: String(item.id || skuId),
        sku_id: skuId,
        name,
        quantity,
        price,
        priceText: price > 0 ? price.toFixed(2) : '',
        imageUrl,
        image_url: imageUrl,
        lineAmount,
        line_amount: lineAmount,
        lineAmountText: lineAmount > 0 ? lineAmount.toFixed(2) : '',
        installTip,
        install_tip: installTip,
        reason: item.reason || '适合当前场景',
      };
    })
    .filter(Boolean);
}

function hasRealImageUrl(url) {
  return Boolean(url && url !== PLACEHOLDER_PRODUCT_IMAGE);
}

function parseQuoteData(content) {
  const value = String(content || '');
  const match = value.match(/<quote_data>([\s\S]*?)<\/quote_data>/);
  if (!match) {
    const openIndex = value.indexOf('<quote_data>');
    return {
      displayContent: openIndex >= 0 ? value.slice(0, openIndex).trim() : value,
      quoteDataItems: [],
    };
  }

  let quoteDataItems = [];
  try {
    quoteDataItems = normalizeQuoteDataItems(JSON.parse(match[1]));
  } catch (error) {
    quoteDataItems = [];
  }

  return {
    displayContent: value.replace(match[0], '').trim(),
    quoteDataItems,
  };
}

function quoteDataItemsFromMeta(meta) {
  const value = meta && typeof meta === 'object' ? meta : {};
  const quoteDataItems = normalizeQuoteDataItems(value.quote_data_items || []);
  if (quoteDataItems.length) {
    return quoteDataItems;
  }
  return normalizeQuoteDataItems(value.recommended_items || []);
}

function mergeQuoteDataItems(primaryItems, fallbackItems) {
  const primary = normalizeQuoteDataItems(primaryItems);
  const fallback = normalizeQuoteDataItems(fallbackItems);
  if (!primary.length) return fallback;
  if (!fallback.length) return primary;

  const fallbackMap = new Map(fallback.map((item) => [Number(item.sku_id), item]));
  return primary.map((item) => {
    const backup = fallbackMap.get(Number(item.sku_id));
    if (!backup) return item;

    const price = item.price > 0 ? item.price : backup.price;
    const quantity = item.quantity || backup.quantity || 1;
    const lineAmount = Number(item.lineAmount || backup.lineAmount || (price * quantity) || 0);
    const imageUrl = hasRealImageUrl(item.imageUrl) ? item.imageUrl : backup.imageUrl;

    return {
      ...backup,
      ...item,
      price,
      quantity,
      imageUrl,
      image_url: imageUrl,
      priceText: price > 0 ? price.toFixed(2) : '',
      lineAmount,
      line_amount: lineAmount,
      lineAmountText: lineAmount > 0 ? lineAmount.toFixed(2) : '',
    };
  });
}

function sumQuoteDataItems(items) {
  const total = (items || []).reduce((sum, item) => {
    const lineAmount = Number(item.lineAmount || item.line_amount || 0);
    if (lineAmount > 0) return sum + lineAmount;
    return sum + Number(item.price || 0) * Number(item.quantity || 1);
  }, 0);
  return Number(total.toFixed(2));
}

function uniq(values) {
  return values.filter((value, index, array) => value && array.indexOf(value) === index);
}

function buildPlanInspection(items) {
  if (!items || !items.length) return null;
  const text = items.map((item) => `${item.name || ''} ${item.reason || ''}`).join(' ');
  const hasGateway = textHas(text, ['网关', 'gateway', 'hub']);
  const hasControl = textHas(text, ['开关', '面板', '遥控器', 'switch', 'panel']);
  const hasLight = textHas(text, ['灯', '照明', '吸顶灯', '筒灯', '灯带', 'light']);
  const hasSensor = textHas(text, ['传感器', '人体', '门窗', '温湿度', 'sensor', '感应']);
  const hasSecurity = textHas(text, ['摄像', '门锁', '安防', 'camera', 'lock']);
  const hasCurtain = textHas(text, ['窗帘', '电机', 'curtain']);
  const coverage = [hasGateway, hasControl, hasLight, hasSensor, hasSecurity, hasCurtain]
    .filter(Boolean)
    .length;
  const score = Math.min(98, 64 + coverage * 7 + Math.min(items.length, 4) * 3);
  const tags = uniq([
    hasGateway ? '网关联动' : '',
    hasControl ? '本地控制' : '',
    hasLight ? '灯光场景' : '',
    hasSensor ? '自动感应' : '',
    hasSecurity ? '安防看护' : '',
    hasCurtain ? '窗帘联动' : '',
  ]);
  const highlights = uniq([
    hasControl && hasLight ? '已包含控制设备与照明设备，可形成基础灯光场景闭环。' : '',
    hasSensor ? '加入感应设备后，可扩展人来灯亮、离开延时关闭等自动化。' : '',
    hasGateway ? '方案包含网关或中枢，后续接入多设备联动更稳定。' : '',
    items.length >= 3 ? '清单覆盖多个设备类型，适合作为可落地的初版方案。' : '',
  ]);
  const riskTips = uniq([
    !hasGateway && items.length >= 2 ? '若设备依赖 Zigbee、蓝牙 Mesh 或 Matter，需要确认家中是否已有网关。' : '',
    hasControl ? '开关类设备需要确认零火线、底盒深度和原线路数量。' : '',
    hasLight ? '灯具类设备需要确认尺寸、功率、回路和安装位置。' : '',
    hasSensor ? '传感器建议避开遮挡物、强光和空调出风口。' : '',
    hasCurtain ? '窗帘电机需要提前确认轨道类型和供电方式。' : '',
  ]);

  return {
    score,
    scoreText: `${score}分`,
    tags: tags.length ? tags : ['基础方案'],
    highlights: highlights.length ? highlights : ['AI 已根据当前需求整理可进一步确认的商品组合。'],
    riskTips: riskTips.length ? riskTips : ['最终安装前仍需由商家确认户型、点位和网络环境。'],
  };
}

function mapMessage(item) {
  const sender = item.sender || 'system';
  const parsedQuoteData = parseQuoteData(item.content);
  const metaQuoteDataItems = quoteDataItemsFromMeta(item.meta);
  const quoteDataItems = parsedQuoteData.quoteDataItems.length
    ? mergeQuoteDataItems(parsedQuoteData.quoteDataItems, metaQuoteDataItems)
    : metaQuoteDataItems;
  const quoteTotalAmount = sumQuoteDataItems(quoteDataItems);
  const planInspection = buildPlanInspection(quoteDataItems);
  const displayContent = parsedQuoteData.displayContent
    || (quoteDataItems.length ? '已为你整理一版可生成报价的方案清单。' : '');
  return {
    ...item,
    sender,
    displayContent,
    quoteDataItems,
    quoteTotalAmount,
    quoteTotalText: quoteTotalAmount > 0 ? quoteTotalAmount.toFixed(2) : '',
    planInspection,
    hasQuoteData: quoteDataItems.length > 0,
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

function getErrorStatus(error) {
  if (error && error.statusCode) {
    return Number(error.statusCode);
  }

  const match = String((error && error.message) || '').match(/HTTP\s+(\d+)/i);
  return match ? Number(match[1]) : 0;
}

function isPermanentStreamError(error) {
  return [401, 403, 404].includes(getErrorStatus(error));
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

  onLoad() {
    this.eventTask = null;
    this.eventStreamActive = false;
    this.eventStreamStopped = false;
    this.scrollTimer = null;
    this.pageVisible = false;
  },

  onShow() {
    this.pageVisible = true;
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

    const conversationId = this.data.conversationId;
    if (conversationId) {
      this.refreshMessages().then((ok) => {
        if (this.pageVisible && ok && String(this.data.conversationId) === String(conversationId)) {
          this.startConversationEvents(conversationId);
        }
      });
    }
  },

  onHide() {
    this.pageVisible = false;
    this.stopConversationEvents();
  },

  onUnload() {
    this.pageVisible = false;
    this.stopConversationEvents();
    if (this.scrollTimer) {
      clearTimeout(this.scrollTimer);
      this.scrollTimer = null;
    }
  },

  startConversationEvents(conversationId) {
    if (!this.pageVisible || !conversationId || this.eventStreamActive) return;

    this.eventStreamStopped = false;
    this.eventStreamActive = true;
    requestSse({
      url: `/mp/conversations/${conversationId}/events`,
      method: 'GET',
      onTask: (task) => {
        this.eventTask = task;
      },
      onEvent: (event, payload) => this.handleConversationEvent(event, payload),
    })
      .catch((error) => {
        if (isPermanentStreamError(error) && String(this.data.conversationId) === String(conversationId)) {
          this.handleInvalidConversation('上次会话已失效，请重新开始咨询');
          return;
        }
      })
      .finally(() => {
        this.eventStreamActive = false;
        this.eventTask = null;
        if (!this.eventStreamStopped && String(this.data.conversationId) === String(conversationId)) {
          setTimeout(() => this.startConversationEvents(conversationId), 1200);
        }
      });
  },

  stopConversationEvents() {
    this.eventStreamStopped = true;
    this.eventStreamActive = false;
    if (this.eventTask && typeof this.eventTask.abort === 'function') {
      this.eventTask.abort();
    }
    this.eventTask = null;
  },

  handleInvalidConversation(message) {
    clearLastConversationId();
    this.stopConversationEvents();
    this.setData({
      conversationId: '',
      messages: [],
      conversation: null,
      latestQuote: null,
      errorMessage: message || '会话已失效，请重新开始咨询',
    });
  },

  handleConversationEvent(event, payload) {
    if (event === 'staff_message' && payload && payload.message) {
      const incoming = mapMessage(payload.message);
      const exists = this.data.messages.some((message) => Number(message.id) === Number(incoming.id));
      if (!exists) {
        this.appendMessage(incoming);
      }
      return;
    }

    if (event === 'human_takeover_state' && payload) {
      this.setData({
        conversation: this.data.conversation
          ? {
              ...this.data.conversation,
              is_human_taken_over: Boolean(payload.is_human_taken_over),
            }
          : this.data.conversation,
      });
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
    this.scheduleScrollToBottom();
  },

  scheduleScrollToBottom() {
    if (this.scrollTimer) {
      clearTimeout(this.scrollTimer);
    }

    this.scrollTimer = setTimeout(() => {
      wx.pageScrollTo({
        scrollTop: 999999,
        duration: 160,
      });
    }, 80);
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
      const nextMessage = mapMessage({
        ...message,
        content: `${message.content || ''}${content}`,
      });
      return {
        ...nextMessage,
        streaming: true,
      };
    });

    this.setData({ messages });
    this.scheduleScrollToBottom();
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
    this.scheduleScrollToBottom();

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

    if (event === 'human_takeover') {
      this.removeStreamPlaceholder();
      this.setData({
        conversation: this.data.conversation
          ? {
              ...this.data.conversation,
              is_human_taken_over: true,
            }
          : this.data.conversation,
      });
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
    this.scheduleScrollToBottom();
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
      wx.hideKeyboard();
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
        this.startConversationEvents(conversationId);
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
      if (String(error.message || '').includes('404') || getErrorStatus(error) === 404) {
        this.handleInvalidConversation('上次会话已失效，请重新开始咨询');
      }
    } finally {
      this.setData({ sending: false, streaming: false, streamAiMessageId: '' });
    }
  },

  async refreshMessages() {
    if (!this.data.conversationId) return false;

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
      this.scheduleScrollToBottom();
      return true;
    } catch (error) {
      this.setData({ errorMessage: error.message });
      if (String(error.message || '').includes('404') || getErrorStatus(error) === 404) {
        this.handleInvalidConversation('上次会话已失效，请重新开始咨询');
      }
      return false;
    } finally {
      this.setData({ loading: false });
    }
  },

  async generateIntentQuote(e) {
    wx.hideKeyboard();
    const messageId = e.currentTarget.dataset.messageId;
    const message = this.data.messages.find((item) => String(item.id) === String(messageId));
    const items = message && message.quoteDataItems ? message.quoteDataItems : [];

    if (!this.data.conversationId || !items.length) {
      wx.showToast({ title: '暂无可生成报价的商品', icon: 'none' });
      return;
    }

    try {
      this.setData({ sending: true, errorMessage: '' });
      const response = await request({
        url: `/mp/conversations/${this.data.conversationId}/intent-quote`,
        method: 'POST',
        data: {
          remark: '客户根据 AI 推荐卡片生成的意向报价',
          items: items.map((item) => ({
            sku_id: item.sku_id,
            quantity: item.quantity || 1,
          })),
        },
      });

      const latestQuote = mapQuote(response.data);
      if (latestQuote && latestQuote.id) {
        setLastQuoteId(latestQuote.id);
      }
      this.setData({ latestQuote });
      wx.showToast({ title: '已生成报价单', icon: 'success' });
      if (latestQuote && latestQuote.id) {
        setTimeout(() => {
          wx.navigateTo({ url: `/pages/quotes/quotes?quoteId=${latestQuote.id}` });
        }, 350);
      }
    } catch (error) {
      this.setData({ errorMessage: error.message });
      wx.showToast({ title: error.message || '生成失败', icon: 'none' });
    } finally {
      this.setData({ sending: false });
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
