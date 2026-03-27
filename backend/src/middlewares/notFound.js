module.exports = function notFound(req, res) {
  res.status(404).json({
    code: 404,
    message: '接口不存在'
  });
};
