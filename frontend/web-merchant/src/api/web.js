import http from './http';

export function webLogin(data) {
  return http.post('/auth/web-login', data);
}

export function listWebProducts(params) {
  return http.get('/web/products', { params });
}

export function getDashboardStats() {
  return http.get('/web/dashboard/stats');
}

export function listWebConversations(params) {
  return http.get('/web/conversations', { params });
}

export function createWebProduct(data) {
  return http.post('/web/products', data);
}

export function updateWebProduct(productId, data) {
  return http.put(`/web/products/${productId}`, data);
}

export function deleteWebProduct(productId) {
  return http.delete(`/web/products/${productId}`);
}

export function getConversationDetail(conversationId) {
  return http.get(`/web/conversations/${conversationId}`);
}

export function createConversationMessage(conversationId, data) {
  return http.post(`/web/conversations/${conversationId}/messages`, data);
}

export function setConversationHumanTakeover(conversationId, data) {
  return http.patch(`/web/conversations/${conversationId}/human-takeover`, data);
}

export function getAiConversationReply(conversationId, data = {}) {
  return http.post(`/web/conversations/${conversationId}/ai-reply`, data);
}

export function createTicket(data) {
  return http.post('/web/tickets', data);
}

export function listWebTickets(params) {
  return http.get('/web/tickets', { params });
}

export function getTicketDetail(ticketId) {
  return http.get(`/web/tickets/${ticketId}`);
}

export function getAiQuoteSuggestion(data) {
  return http.post('/web/quotes/ai-suggest', data);
}

export function listWebQuotes(params) {
  return http.get('/web/quotes', { params });
}

export function generateQuote(data) {
  return http.post('/web/quotes/generate', data);
}

export function updateQuote(quoteId, data) {
  return http.put(`/web/quotes/${quoteId}`, data);
}

export function getQuoteDetail(quoteId) {
  return http.get(`/web/quotes/${quoteId}`);
}

export function getLatestConversationQuote(conversationId) {
  return http.get(`/web/quotes/latest-by-conversation/${conversationId}`);
}

export function reindexKnowledgeBase(data = {}) {
  return http.post('/web/kb/reindex', data);
}
