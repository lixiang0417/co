const { request } = require('../../utils/request');
const { getSession, getLastConversationId, setChatDraft } = require('../../utils/auth');
const { getProductFallbackImage, getProductPreviewImage } = require('../../utils/image');

function firstPrice(product) {
  const sku = (product.skus || [])[0];
  return sku ? sku.price : '';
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
      return status || '-';
  }
}

Page({
  data: {
    loading: false,
    errorMessage: '',
    categories: [],
    featuredProducts: [],
    latestQuotes: [],
    hasRecentConversation: false,
    recentConversationId: '',
    nickname: '',
  },

  onShow() {
    const session = getSession();
    if (!session) {
      wx.reLaunch({ url: '/pages/login/login' });
      return;
    }

    const recentConversationId = getLastConversationId();
    this.setData({
      nickname: session.nickname || '用户',
      recentConversationId: recentConversationId ? String(recentConversationId) : '',
      hasRecentConversation: !!recentConversationId,
    });

    this.loadHomeData();
  },

  async loadHomeData() {
    const session = getSession();
    if (!session) return;

    try {
      this.setData({ loading: true, errorMessage: '' });
      await Promise.all([
        this.loadCategories(session.merchantId),
        this.loadFeaturedProducts(session.merchantId),
        this.loadLatestQuotes(session.merchantId),
      ]);
    } catch (error) {
      this.setData({ errorMessage: error.message || '加载失败' });
    } finally {
      this.setData({ loading: false });
      wx.stopPullDownRefresh();
    }
  },

  onPullDownRefresh() {
    this.loadHomeData();
  },

  async loadCategories(merchantId) {
    const response = await request({
      url: '/mp/products/categories',
      method: 'GET',
      params: { merchant_id: merchantId },
    });

    this.setData({
      categories: (response.data || []).slice(0, 8),
    });
  },

  async loadFeaturedProducts(merchantId) {
    const response = await request({
      url: '/mp/products',
      method: 'GET',
      params: {
        merchant_id: merchantId,
        has_stock: 1,
        page: 1,
        page_size: 6,
      },
    });

    const featuredProducts = (response.data.list || []).map((product) => ({
      ...product,
      previewImage: getProductPreviewImage(product),
      displayPrice: firstPrice(product),
    }));

    this.setData({ featuredProducts });
  },

  async loadLatestQuotes(merchantId) {
    const response = await request({
      url: '/mp/quotes',
      method: 'GET',
      params: {
        merchant_id: merchantId,
        page: 1,
        page_size: 3,
      },
    });

    const latestQuotes = (response.data.list || []).map((item) => ({
      ...item,
      statusText: mapQuoteStatus(item.status),
    }));

    this.setData({ latestQuotes });
  },

  goChat() {
    wx.switchTab({ url: '/pages/chat/chat' });
  },

  goQuotes() {
    wx.navigateTo({ url: '/pages/quotes/quotes' });
  },

  continueConversation() {
    wx.switchTab({ url: '/pages/chat/chat' });
  },

  openCategoryPage(e) {
    const categoryId = e.currentTarget.dataset.id;
    const categoryName = e.currentTarget.dataset.name;
    wx.navigateTo({
      url: `/pages/category-products/category-products?categoryId=${categoryId}&categoryName=${encodeURIComponent(categoryName)}`,
    });
  },

  goDetail(e) {
    const productId = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/product-detail/product-detail?productId=${productId}` });
  },

  goConsult(e) {
    const name = e.currentTarget.dataset.name;
    setChatDraft(`我想了解 ${name} 的安装方案和报价。`);
    wx.switchTab({ url: '/pages/chat/chat' });
  },

  openQuote(e) {
    const quoteId = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/quotes/quotes?quoteId=${quoteId}` });
  },

  onImageError(e) {
    const index = e.currentTarget.dataset.index;
    const product = this.data.featuredProducts[index];
    this.setData({
      [`featuredProducts[${index}].previewImage`]: getProductFallbackImage(product),
    });
  },
});
