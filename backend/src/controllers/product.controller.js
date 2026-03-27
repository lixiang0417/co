const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const productService = require('../services/product.service');

exports.listForMiniProgram = asyncHandler(async (req, res) => {
  const data = await productService.listProducts(req.query || {});
  return success(res, data, '产品查询成功');
});

exports.listCategoriesForMiniProgram = asyncHandler(async (req, res) => {
  const data = await productService.listCategories({ merchant_id: req.query.merchant_id });
  return success(res, data, '产品分类查询成功');
});

exports.getMiniProgramProductDetail = asyncHandler(async (req, res) => {
  const data = await productService.getProductDetail({
    merchant_id: req.query.merchant_id,
    product_id: req.params.id
  });
  return success(res, data, '产品详情获取成功');
});

exports.listForWeb = asyncHandler(async (req, res) => {
  const data = await productService.listProducts({
    ...req.query,
    merchant_id: req.auth.merchant_id
  });
  return success(res, data, '商家产品查询成功');
});

exports.createForWeb = asyncHandler(async (req, res) => {
  const data = await productService.createProduct({
    merchant_id: req.auth.merchant_id,
    ...req.body
  });
  return success(res, data, '产品创建成功');
});

exports.updateForWeb = asyncHandler(async (req, res) => {
  const data = await productService.updateProduct({
    merchant_id: req.auth.merchant_id,
    product_id: req.params.id,
    ...req.body
  });
  return success(res, data, '产品更新成功');
});

exports.disableForWeb = asyncHandler(async (req, res) => {
  const data = await productService.disableProduct({
    merchant_id: req.auth.merchant_id,
    product_id: req.params.id
  });
  return success(res, data, '产品已下架');
});
