function success(res, data = null, message = 'ok', statusCode = 200) {
  return res.status(statusCode).json({
    code: 0,
    message,
    data
  });
}

module.exports = {
  success
};
