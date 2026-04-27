const { request } = require('../../utils/request');
const { defaultMerchantId } = require('../../utils/config');
const { setSession, getDeviceOpenId } = require('../../utils/auth');

function getWxLoginCode() {
  return new Promise((resolve) => {
    if (!wx.login) {
      resolve('');
      return;
    }

    wx.login({
      success(res) {
        resolve(res.code || '');
      },
      fail() {
        resolve('');
      },
    });
  });
}

Page({
  data: {
    loading: false,
    errorMessage: '',
    form: {
      nickname: '',
      phone: '',
    },
  },

  onNicknameInput(e) {
    this.setData({ 'form.nickname': e.detail.value });
  },

  onPhoneInput(e) {
    this.setData({ 'form.phone': e.detail.value });
  },

  saveSession(payload, fallback) {
    const user = payload.user || {};
    setSession({
      token: payload.token,
      merchantId: defaultMerchantId,
      userId: Number(user.id || 0),
      nickname: user.nickname || fallback.nickname || '智能家居用户',
      wechatOpenId: user.wechat_openid || fallback.wechatOpenId,
      role: user.role || 'customer',
      phone: user.phone || fallback.phone || '',
    });
  },

  async enterMiniProgram() {
    const nickname = String(this.data.form.nickname || '').trim();
    const phone = String(this.data.form.phone || '').trim();

    if (phone && !/^1\d{10}$/.test(phone)) {
      wx.showToast({ title: '请输入正确手机号', icon: 'none' });
      return;
    }

    try {
      this.setData({ loading: true, errorMessage: '' });
      const jsCode = await getWxLoginCode();
      const fallbackOpenId = getDeviceOpenId();
      const response = await request({
        url: '/auth/mp-register',
        method: 'POST',
        data: {
          js_code: jsCode || undefined,
          wechat_openid: fallbackOpenId,
          nickname: nickname || '智能家居用户',
          phone: phone || undefined,
        },
      });

      this.saveSession(response.data, {
        nickname,
        phone,
        wechatOpenId: fallbackOpenId,
      });

      wx.reLaunch({
        url: '/pages/products/products',
      });
    } catch (error) {
      const message = error.message || '登录失败，请稍后再试';
      this.setData({ errorMessage: message });
      wx.showToast({ title: message, icon: 'none' });
    } finally {
      this.setData({ loading: false });
    }
  },
});
