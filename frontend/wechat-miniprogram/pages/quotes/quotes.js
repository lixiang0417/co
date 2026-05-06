const { request } = require('../../utils/request');
const { getSession, getLastQuoteId } = require('../../utils/auth');
const { getProductPreviewImage } = require('../../utils/image');

function formatSpec(spec) {
  if (!spec) return '默认规格';
  return Object.keys(spec)
    .map((key) => `${key}: ${spec[key]}`)
    .join(' / ') || '默认规格';
}

function formatDate(value) {
  if (!value) return '';
  const text = String(value).replace('T', ' ');
  return text.length >= 16 ? text.slice(0, 16) : text;
}

function mapStatus(status) {
  switch (status) {
    case 'draft':
      return { text: '待审核', className: 'status-draft' };
    case 'sent':
      return { text: '已发送', className: 'status-sent' };
    case 'accepted':
      return { text: '已确认', className: 'status-sent' };
    case 'rejected':
      return { text: '已取消', className: 'status-rejected' };
    default:
      return { text: status || '处理中', className: 'status-sent' };
  }
}

function mapQuoteSummary(quote) {
  const status = mapStatus(quote.status);
  return {
    ...quote,
    statusText: status.text,
    statusClass: status.className,
    createdText: formatDate(quote.created_at),
  };
}

function mapQuoteDetail(quote) {
  const summary = mapQuoteSummary(quote);
  return {
    ...summary,
    items: (quote.items || []).map((item) => {
      const product = item.sku && item.sku.product ? item.sku.product : {};
      return {
        ...item,
        productImage: getProductPreviewImage(product),
        specText: formatSpec(item.sku && item.sku.spec),
      };
    }),
  };
}

Page({
  data: {
    loading: false,
    detailLoading: false,
    errorMessage: '',
    quotes: [],
    selectedQuote: null,
    queryQuoteId: '',
  },

  onLoad(options) {
    if (options.quoteId) {
      this.setData({ queryQuoteId: String(options.quoteId) });
    }
  },

  async onShow() {
    const session = getSession();
    if (!session) {
      wx.reLaunch({ url: '/pages/login/login' });
      return;
    }

    await this.loadQuotes();
    if (this.data.queryQuoteId || (!this.data.selectedQuote && getLastQuoteId())) {
      this.openQuoteById();
    }
  },

  async loadQuotes() {
    const session = getSession();
    if (!session) return;

    try {
      this.setData({ loading: true, errorMessage: '' });
      const response = await request({
        url: '/mp/quotes',
        method: 'GET',
        params: {
          merchant_id: session.merchantId,
          page: 1,
          page_size: 20,
        },
      });

      this.setData({
        quotes: (response.data.list || []).map(mapQuoteSummary),
      });
    } catch (error) {
      this.setData({ errorMessage: error.message || '报价加载失败' });
    } finally {
      this.setData({ loading: false });
    }
  },

  async openQuoteById(e) {
    const quoteId = e?.currentTarget?.dataset?.id || this.data.queryQuoteId || getLastQuoteId();
    if (!quoteId) {
      wx.showToast({ title: '暂无可查看的报价', icon: 'none' });
      return;
    }

    try {
      this.setData({ detailLoading: true, errorMessage: '' });
      const response = await request({
        url: `/mp/quotes/${quoteId}`,
        method: 'GET',
      });

      this.setData({
        selectedQuote: mapQuoteDetail(response.data),
        queryQuoteId: String(quoteId),
      });
    } catch (error) {
      this.setData({ errorMessage: error.message || '报价详情加载失败', selectedQuote: null });
    } finally {
      this.setData({ detailLoading: false });
    }
  },
});
