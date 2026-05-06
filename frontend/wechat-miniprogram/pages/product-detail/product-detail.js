const { request } = require('../../utils/request');
const { getSession, setChatDraft } = require('../../utils/auth');
const { getProductFallbackImage, getProductPreviewImage } = require('../../utils/image');

function formatSpec(spec) {
  if (!spec) return '-';
  return Object.keys(spec)
    .map((key) => `${key}: ${spec[key]}`)
    .join(' / ');
}

Page({
  data: {
    productId: '',
    loading: false,
    errorMessage: '',
    product: null,
  },

  onLoad(options) {
    this.setData({ productId: options.productId || '' });
    this.loadDetail();
  },

  async loadDetail() {
    const session = getSession();
    if (!session) {
      wx.reLaunch({ url: '/pages/login/login' });
      return;
    }

    try {
      this.setData({ loading: true, errorMessage: '' });
      const response = await request({
        url: `/mp/products/${this.data.productId}`,
        method: 'GET',
        params: { merchant_id: session.merchantId },
      });
      const product = response.data;
      product.previewImage = getProductPreviewImage(product);
      product.skus = (product.skus || []).map((sku) => ({
        ...sku,
        specText: formatSpec(sku.spec),
      }));
      this.setData({ product });
      wx.setNavigationBarTitle({ title: product.name || '产品详情' });
    } catch (error) {
      this.setData({ errorMessage: error.message });
    } finally {
      this.setData({ loading: false });
    }
  },

  goConsult() {
    const name = this.data.product?.name || '该产品';
    setChatDraft(`我想基于 ${name} 做一份初步报价清单，请先帮我推荐基础方案。`);
    wx.switchTab({ url: '/pages/chat/chat' });
  },

  onImageError() {
    this.setData({ 'product.previewImage': getProductFallbackImage(this.data.product) });
  },
});
