const { baseUrl } = require('./config');
const { getSession } = require('./auth');

function buildQuery(params = {}) {
  const items = Object.keys(params)
    .filter((key) => params[key] !== '' && params[key] !== undefined && params[key] !== null)
    .map((key) => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`);

  return items.length ? `?${items.join('&')}` : '';
}

function request({ url, method = 'GET', data, params, header }) {
  return new Promise((resolve, reject) => {
    const session = getSession();
    const mergedHeader = Object.assign(
      {
        'content-type': 'application/json',
      },
      header || {}
    );

    if (session && session.token) {
      mergedHeader.Authorization = `Bearer ${session.token}`;
    }

    wx.request({
      url: `${baseUrl}${url}${buildQuery(params)}`,
      method,
      data,
      header: mergedHeader,
      timeout: 65000,
      success(res) {
        const payload = res.data || {};
        if (res.statusCode >= 200 && res.statusCode < 300 && payload.code === 0) {
          resolve(payload);
          return;
        }

        const error = new Error(payload.message || `请求失败（HTTP ${res.statusCode}）`);
        error.statusCode = res.statusCode;
        error.payload = payload;
        reject(error);
      },
      fail(error) {
        reject(new Error(error.errMsg || '网络请求失败'));
      },
    });
  });
}

module.exports = {
  request,
};
