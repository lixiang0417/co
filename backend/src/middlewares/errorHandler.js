const ApiError = require('../utils/ApiError');

module.exports = function errorHandler(err, req, res, next) {
  if (err instanceof ApiError) {
    return res.status(err.statusCode).json({
      code: err.statusCode,
      message: err.message,
      details: err.details
    });
  }

  if (err.name === 'SequelizeValidationError' || err.name === 'SequelizeUniqueConstraintError') {
    return res.status(400).json({
      code: 400,
      message: '数据库校验失败',
      details: err.errors ? err.errors.map((item) => item.message) : err.message
    });
  }

  console.error('[ERROR]', err);
  return res.status(500).json({
    code: 500,
    message: '服务器内部错误',
    details: process.env.NODE_ENV === 'production' ? null : err.message
  });
};
