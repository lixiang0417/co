const config = require('../config/env');

let redisClient = null;
let redisReady = false;

const memoryStore = new Map();

function now() {
  return Date.now();
}

function shouldUseRedis() {
  return String(config.cache.driver || '').toLowerCase() === 'redis';
}

function buildNamespacedKey(key) {
  return `${config.cache.namespace}:${key}`;
}

function getRedisClient() {
  if (!shouldUseRedis()) {
    return null;
  }

  if (redisClient) {
    return redisClient;
  }

  try {
    const Redis = require('ioredis');
    redisClient = new Redis(config.cache.redisUrl, {
      lazyConnect: true,
      maxRetriesPerRequest: 1,
      enableOfflineQueue: false
    });

    redisClient.on('ready', () => {
      redisReady = true;
    });
    redisClient.on('end', () => {
      redisReady = false;
    });
    redisClient.on('error', () => {
      redisReady = false;
    });
  } catch (error) {
    redisClient = null;
    redisReady = false;
  }

  return redisClient;
}

async function ensureRedisReady() {
  const client = getRedisClient();
  if (!client) {
    return null;
  }

  if (redisReady) {
    return client;
  }

  try {
    await client.connect();
    redisReady = true;
    return client;
  } catch (error) {
    redisReady = false;
    return null;
  }
}

function getMemory(key) {
  const record = memoryStore.get(key);
  if (!record) {
    return null;
  }

  if (record.expiresAt && record.expiresAt <= now()) {
    memoryStore.delete(key);
    return null;
  }

  return record.value;
}

function setMemory(key, value, ttlSeconds) {
  const ttl = Math.max(Number(ttlSeconds) || 0, 0);
  memoryStore.set(key, {
    value,
    expiresAt: ttl ? now() + ttl * 1000 : 0
  });
}

async function get(key) {
  const namespacedKey = buildNamespacedKey(key);
  const client = await ensureRedisReady();

  if (client) {
    try {
      const value = await client.get(namespacedKey);
      return value ? JSON.parse(value) : null;
    } catch (error) {
      redisReady = false;
    }
  }

  return getMemory(namespacedKey);
}

async function set(key, value, ttlSeconds) {
  const namespacedKey = buildNamespacedKey(key);
  const client = await ensureRedisReady();

  if (client) {
    try {
      await client.set(namespacedKey, JSON.stringify(value), 'EX', Math.max(Number(ttlSeconds) || 1, 1));
      return;
    } catch (error) {
      redisReady = false;
    }
  }

  setMemory(namespacedKey, value, ttlSeconds);
}

async function invalidatePrefix(prefix) {
  const namespacedPrefix = buildNamespacedKey(prefix);
  const client = await ensureRedisReady();

  if (client) {
    try {
      const stream = client.scanStream({ match: `${namespacedPrefix}*`, count: 100 });
      for await (const keys of stream) {
        if (keys.length) {
          await client.del(keys);
        }
      }
      return;
    } catch (error) {
      redisReady = false;
    }
  }

  for (const key of memoryStore.keys()) {
    if (key.startsWith(namespacedPrefix)) {
      memoryStore.delete(key);
    }
  }
}

function status() {
  return {
    driver: shouldUseRedis() ? 'redis' : 'memory',
    redisReady,
    memoryItems: memoryStore.size
  };
}

module.exports = {
  get,
  set,
  invalidatePrefix,
  status
};
