const cacheService = require('../services/cache.service');

function defaultKeyBuilder(req) {
  return `${req.method}:${req.originalUrl}`;
}

function cacheResponse({ ttl = 60, keyBuilder = defaultKeyBuilder }) {
  return async function cacheMiddleware(req, res, next) {
    if (req.method !== 'GET') {
      return next();
    }

    const cacheKey = keyBuilder(req);
    if (!cacheKey) {
      return next();
    }

    try {
      const cached = await cacheService.get(cacheKey);
      if (cached) {
        res.set('X-Cache', 'HIT');
        return res.status(cached.statusCode || 200).json(cached.body);
      }
    } catch (error) {
      return next();
    }

    const originalJson = res.json.bind(res);
    res.json = (body) => {
      if (res.statusCode >= 200 && res.statusCode < 300) {
        cacheService
          .set(cacheKey, { statusCode: res.statusCode, body }, ttl)
          .catch(() => {});
      }
      res.set('X-Cache', 'MISS');
      return originalJson(body);
    };

    return next();
  };
}

module.exports = {
  cacheResponse
};
