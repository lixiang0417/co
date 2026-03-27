const jwt = require('jsonwebtoken');
const config = require('../config/env');
const ApiError = require('../utils/ApiError');

function auth(req, res, next) {
  const authHeader = req.headers.authorization || '';
  const token = authHeader.startsWith('Bearer ') ? authHeader.slice(7) : null;

  if (!token) {
    return next(new ApiError(401, '未登录或 token 缺失'));
  }

  try {
    const payload = jwt.verify(token, config.jwtSecret);
    req.auth = payload;
    return next();
  } catch (error) {
    return next(new ApiError(401, 'token 无效或已过期'));
  }
}

function requireRoles(...roles) {
  return function roleGuard(req, res, next) {
    if (!req.auth || !roles.includes(req.auth.role)) {
      return next(new ApiError(403, '没有访问权限'));
    }
    return next();
  };
}

function requireClient(client) {
  return function clientGuard(req, res, next) {
    if (!req.auth || req.auth.client !== client) {
      return next(new ApiError(403, `仅允许 ${client} 端访问`));
    }
    return next();
  };
}

module.exports = {
  auth,
  requireRoles,
  requireClient
};
