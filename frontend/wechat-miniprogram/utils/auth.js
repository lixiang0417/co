const SESSION_KEY = 'smart_home_mp_session';
const LAST_CONVERSATION_ID_KEY = 'smart_home_last_conversation_id';
const CHAT_DRAFT_KEY = 'smart_home_chat_draft';
const LAST_QUOTE_ID_KEY = 'smart_home_last_quote_id';
const DEVICE_OPENID_KEY = 'smart_home_device_openid';

function getSession() {
  return wx.getStorageSync(SESSION_KEY) || null;
}

function setSession(payload) {
  wx.setStorageSync(SESSION_KEY, payload);
}

function clearSession() {
  wx.removeStorageSync(SESSION_KEY);
}

function getLastConversationId() {
  return wx.getStorageSync(LAST_CONVERSATION_ID_KEY) || '';
}

function setLastConversationId(id) {
  wx.setStorageSync(LAST_CONVERSATION_ID_KEY, id);
}

function clearLastConversationId() {
  wx.removeStorageSync(LAST_CONVERSATION_ID_KEY);
}

function getChatDraft() {
  return wx.getStorageSync(CHAT_DRAFT_KEY) || '';
}

function setChatDraft(value) {
  wx.setStorageSync(CHAT_DRAFT_KEY, value);
}

function clearChatDraft() {
  wx.removeStorageSync(CHAT_DRAFT_KEY);
}

function getLastQuoteId() {
  return wx.getStorageSync(LAST_QUOTE_ID_KEY) || '';
}

function setLastQuoteId(id) {
  wx.setStorageSync(LAST_QUOTE_ID_KEY, id);
}

function clearLastQuoteId() {
  wx.removeStorageSync(LAST_QUOTE_ID_KEY);
}

function getDeviceOpenId() {
  let openid = wx.getStorageSync(DEVICE_OPENID_KEY);
  if (!openid) {
    openid = `local_mp_${Date.now()}_${Math.floor(Math.random() * 100000)}`;
    wx.setStorageSync(DEVICE_OPENID_KEY, openid);
  }
  return openid;
}

function clearDeviceOpenId() {
  wx.removeStorageSync(DEVICE_OPENID_KEY);
}

module.exports = {
  getSession,
  setSession,
  clearSession,
  getLastConversationId,
  setLastConversationId,
  clearLastConversationId,
  getChatDraft,
  setChatDraft,
  clearChatDraft,
  getLastQuoteId,
  setLastQuoteId,
  clearLastQuoteId,
  getDeviceOpenId,
  clearDeviceOpenId,
};
