const { baseUrl } = require('../../utils/config');
const { request } = require('../../utils/request');
const {
  getSession,
  setSession,
  clearSession,
  getLastConversationId,
  clearLastConversationId,
  clearChatDraft,
} = require('../../utils/auth');

Page({
  data: {
    session: {},
    lastConversationId: '',
    baseUrl,
  },

  onShow() {
    this.syncData();
  },

  syncData() {
    this.setData({
      session: getSession() || {},
      lastConversationId: getLastConversationId(),
    });
  },

  async switchCustomer(payload) {
    try {
      const response = await request({
        url: '/auth/mp-login',
        method: 'POST',
        data: {
          user_id: payload.userId,
          wechat_openid: payload.wechatOpenId,
        },
      });

      const user = response.data.user || {};
      setSession({
        token: response.data.token,
        merchantId: payload.merchantId,
        userId: user.id || payload.userId,
        nickname: user.nickname || payload.nickname,
        wechatOpenId: user.wechat_openid || payload.wechatOpenId,
        role: user.role || 'customer',
      });

      this.syncData();
      wx.showToast({ title: `已切换为${payload.nickname}`, icon: 'none' });
    } catch (error) {
      wx.showToast({ title: error.message, icon: 'none' });
    }
  },

  useCustomerA() {
    this.switchCustomer({
      merchantId: 1,
      userId: 3,
      nickname: '阿明',
      wechatOpenId: 'oWxOpenId_A',
    });
  },

  useCustomerB() {
    this.switchCustomer({
      merchantId: 1,
      userId: 4,
      nickname: '小芳',
      wechatOpenId: 'oWxOpenId_B',
    });
  },

  goQuotes() {
    wx.navigateTo({
      url: '/pages/quotes/quotes',
    });
  },

  clearAll() {
    clearSession();
    clearLastConversationId();
    clearChatDraft();
    this.syncData();
    wx.showToast({ title: '已清空缓存', icon: 'none' });
  },
});
