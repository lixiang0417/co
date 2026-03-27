const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const aiProxyService = require('../services/aiProxy.service');

// 商家后台触发向量索引重建（RAG）
exports.reindexKnowledgeBase = asyncHandler(async (req, res) => {
  const reset = Boolean(req.body.reset);
  const data = await aiProxyService.requestKbReindex({
    merchant_id: req.auth.merchant_id,
    reset
  });
  return success(res, data, '知识库向量索引已更新');
});
