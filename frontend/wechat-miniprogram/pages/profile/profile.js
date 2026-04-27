const {
  getSession,
  clearSession,
  getLastConversationId,
  clearLastConversationId,
  clearChatDraft,
  clearLastQuoteId,
} = require('../../utils/auth');

function firstNameChar(name) {
  const value = String(name || '').trim();
  return value ? value.slice(0, 1) : '家';
}

Page({
  data: {
    session: {},
    displayName: '智能家居用户',
    avatarText: '家',
    phoneText: '未填写手机号',
    lastConversationText: '暂无咨询记录',
  },

  onShow() {
    this.syncData();
  },

  syncData() {
    const session = getSession();
    if (!session) {
      wx.reLaunch({ url: '/pages/login/login' });
      return;
    }

    const lastConversationId = getLastConversationId();
    const displayName = session.nickname || '智能家居用户';
    this.setData({
      session,
      displayName,
      avatarText: firstNameChar(displayName),
      phoneText: session.phone ? `手机号 ${session.phone}` : '未填写手机号',
      lastConversationText: lastConversationId ? `最近咨询 #${lastConversationId}` : '暂无咨询记录',
    });
  },

  goChat() {
    wx.switchTab({ url: '/pages/chat/chat' });
  },

  goQuotes() {
    wx.navigateTo({
      url: '/pages/quotes/quotes',
    });
  },

  logout() {
    wx.showModal({
      title: '退出登录',
      content: '退出后，本机将清除当前登录状态和临时咨询入口。',
      confirmText: '退出',
      confirmColor: '#0f766e',
      success: (res) => {
        if (!res.confirm) return;
        clearSession();
        clearLastConversationId();
        clearLastQuoteId();
        clearChatDraft();
        wx.reLaunch({ url: '/pages/login/login' });
      },
    });
  },
});
