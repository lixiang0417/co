const { request } = require('../../utils/request');
const { setSession } = require('../../utils/auth');

Page({
  data: {
    loading: false,
    errorMessage: '',
    form: {
      merchantId: 1,
      userId: 3,
      nickname: '客户-阿明',
      wechatOpenId: 'oWxOpenId_A',
    },
  },

  onMerchantIdInput(e) {
    this.setData({ 'form.merchantId': Number(e.detail.value || 0) });
  },

  onUserIdInput(e) {
    this.setData({ 'form.userId': Number(e.detail.value || 0) });
  },

  onNicknameInput(e) {
    this.setData({ 'form.nickname': e.detail.value });
  },

  onWechatOpenIdInput(e) {
    this.setData({ 'form.wechatOpenId': e.detail.value });
  },

  usePresetA() {
    this.setData({
      form: {
        merchantId: 1,
        userId: 3,
        nickname: '客户-阿明',
        wechatOpenId: 'oWxOpenId_A',
      },
    });
  },

  usePresetB() {
    this.setData({
      form: {
        merchantId: 1,
        userId: 4,
        nickname: '客户-小芳',
        wechatOpenId: 'oWxOpenId_B',
      },
    });
  },

  async submitLogin() {
    const { merchantId, userId, nickname, wechatOpenId } = this.data.form;

    if (!merchantId || !userId) {
      wx.showToast({
        title: 'merchant_id 和 user_id 必填',
        icon: 'none',
      });
      return;
    }

    try {
      this.setData({ loading: true, errorMessage: '' });
      const response = await request({
        url: '/auth/mp-login',
        method: 'POST',
        data: {
          user_id: Number(userId),
          wechat_openid: wechatOpenId || undefined,
        },
      });

      const payload = response.data;
      const user = payload.user || {};

      setSession({
        token: payload.token,
        merchantId: Number(merchantId),
        userId: Number(user.id || userId),
        nickname: user.nickname || nickname,
        wechatOpenId: user.wechat_openid || wechatOpenId,
        role: user.role || 'customer',
      });

      wx.reLaunch({
        url: '/pages/products/products',
      });
    } catch (error) {
      this.setData({ errorMessage: error.message });
      wx.showToast({ title: error.message, icon: 'none' });
    } finally {
      this.setData({ loading: false });
    }
  },
});
