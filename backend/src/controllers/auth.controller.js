const asyncHandler = require('../middlewares/asyncHandler');
const { success } = require('../utils/apiResponse');
const authService = require('../services/auth.service');

exports.webLogin = asyncHandler(async (req, res) => {
  const data = await authService.webLogin(req.body || {});
  return success(res, data, 'web 登录成功');
});

exports.mpLogin = asyncHandler(async (req, res) => {
  const data = await authService.mpLogin(req.body || {});
  return success(res, data, '小程序登录成功');
});

exports.mpRegister = asyncHandler(async (req, res) => {
  const data = await authService.mpRegister(req.body || {});
  return success(
    res,
    data,
    data.is_new ? 'mp register success' : 'mp account exists, logged in',
    data.is_new ? 201 : 200
  );
});

exports.me = asyncHandler(async (req, res) => {
  const data = await authService.getCurrentUser(req.auth);
  return success(res, data, '获取当前用户成功');
});
