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
    categoryId: '',
    categoryName: '',
    loading: false,
    errorMessage: '',
    products: [],
  },

  onLoad(options) {
    this.setData({
      categoryId: options.categoryId || '',
      categoryName: decodeURIComponent(options.categoryName || ''),
    });
    if (this.data.categoryName) {
      wx.setNavigationBarTitle({ title: this.data.categoryName });
    }
    this.loadProducts();
  },

  async loadProducts() {
    const session = getSession();
    if (!session) {
      wx.reLaunch({ url: '/pages/login/login' });
      return;
    }

    try {
      this.setData({ loading: true, errorMessage: '' });
      const response = await request({
        url: '/mp/products',
        method: 'GET',
        params: {
          merchant_id: session.merchantId,
          category_id: this.data.categoryId,
          has_stock: 1,
          page: 1,
          page_size: 50,
        },
      });

      this.setData({
        products: (response.data.list || []).map((product) => {
          const skus = (product.skus || []).map((sku) => ({
            ...sku,
            specText: formatSpec(sku.spec),
          }));
          return {
            ...product,
            previewImage: getProductPreviewImage(product),
            skus,
            firstSku: skus[0] || null,
          };
        }),
      });
    } catch (error) {
      this.setData({ errorMessage: error.message });
    } finally {
      this.setData({ loading: false });
    }
  },

  goDetail(e) {
    const productId = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/product-detail/product-detail?productId=${productId}` });
  },

  goConsult(e) {
    const name = e.currentTarget.dataset.name;
    const categoryName = this.data.categoryName || '该类型产品';
    setChatDraft(`我想做${categoryName}，重点了解 ${name} 的安装方案和初步报价。`);
    wx.switchTab({ url: '/pages/chat/chat' });
  },

  onImageError(e) {
    const index = e.currentTarget.dataset.index;
    const product = this.data.products[index];
    this.setData({ [`products[${index}].previewImage`]: getProductFallbackImage(product) });
  },
});
