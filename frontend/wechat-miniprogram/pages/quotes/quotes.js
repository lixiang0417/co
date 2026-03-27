const { request } = require('../../utils/request');
const { getSession, getLastQuoteId } = require('../../utils/auth');

function formatSpec(spec) {
  if (!spec) return '-';
  return Object.keys(spec)
    .map((key) => `${key}: ${spec[key]}`)
    .join(' / ');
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

  onShow() {
    const session = getSession();
    if (!session) {
      wx.reLaunch({ url: '/pages/login/login' });
      return;
    }

    this.loadQuotes();
    if (this.data.queryQuoteId) {
      this.openQuoteById();
    }
  },

  onQuoteIdInput(e) {
    this.setData({ queryQuoteId: e.detail.value });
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

      this.setData({ quotes: response.data.list || [] });
    } catch (error) {
      this.setData({ errorMessage: error.message });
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

      const selectedQuote = {
        ...response.data,
        items: (response.data.items || []).map((item) => ({
          ...item,
          specText: formatSpec(item.sku && item.sku.spec),
        })),
      };

      this.setData({ selectedQuote, queryQuoteId: String(quoteId) });
    } catch (error) {
      this.setData({ errorMessage: error.message, selectedQuote: null });
    } finally {
      this.setData({ detailLoading: false });
    }
  },
});
