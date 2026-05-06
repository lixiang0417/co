const { baseUrl } = require('./config');
const { getSession } = require('./auth');

function buildQuery(params = {}) {
  const items = Object.keys(params)
    .filter((key) => params[key] !== '' && params[key] !== undefined && params[key] !== null)
    .map((key) => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`);

  return items.length ? `?${items.join('&')}` : '';
}

function decodeChunk(arrayBuffer) {
  if (typeof TextDecoder !== 'undefined') {
    return new TextDecoder('utf-8').decode(arrayBuffer);
  }

  const bytes = new Uint8Array(arrayBuffer);
  let binary = '';
  for (let index = 0; index < bytes.length; index += 1) {
    binary += String.fromCharCode(bytes[index]);
  }
  return decodeURIComponent(escape(binary));
}

function parseFrame(frame) {
  const lines = String(frame || '').split(/\r?\n/);
  let event = 'message';
  const dataLines = [];

  lines.forEach((line) => {
    if (line.indexOf('event:') === 0) {
      event = line.slice(6).trim() || 'message';
    } else if (line.indexOf('data:') === 0) {
      dataLines.push(line.slice(5).trim());
    }
  });

  const raw = dataLines.join('\n');
  let data = {};
  if (raw) {
    try {
      data = JSON.parse(raw);
    } catch (error) {
      data = { raw };
    }
  }

  return { event, data };
}

function requestSse({ url, method = 'GET', data, params, header, onEvent, onTask }) {
  return new Promise((resolve, reject) => {
    const session = getSession();
    const mergedHeader = Object.assign(
      {
        'content-type': 'application/json',
        Accept: 'text/event-stream',
      },
      header || {}
    );

    if (session && session.token) {
      mergedHeader.Authorization = `Bearer ${session.token}`;
    }

    let buffer = '';
    let completed = false;
    const task = wx.request({
      url: `${baseUrl}${url}${buildQuery(params)}`,
      method,
      data,
      header: mergedHeader,
      timeout: 95000,
      enableChunked: true,
      success(res) {
        if (res.statusCode < 200 || res.statusCode >= 300) {
          const message = res.data && res.data.message
            ? res.data.message
            : `stream request failed: HTTP ${res.statusCode}`;
          const error = new Error(message);
          error.statusCode = res.statusCode;
          reject(error);
          return;
        }
        if (!completed) {
          completed = true;
          resolve();
        }
      },
      fail(error) {
        reject(new Error(error.errMsg || 'stream request failed'));
      },
    });

    if (typeof onTask === 'function') {
      onTask(task);
    }

    if (!task || typeof task.onChunkReceived !== 'function') {
      reject(new Error('stream chunk is not supported'));
      return;
    }

    task.onChunkReceived((res) => {
      buffer += decodeChunk(res.data);
      let boundaryIndex = buffer.indexOf('\n\n');

      while (boundaryIndex >= 0) {
        const frame = buffer.slice(0, boundaryIndex);
        buffer = buffer.slice(boundaryIndex + 2);
        const parsed = parseFrame(frame);
        if (typeof onEvent === 'function') {
          onEvent(parsed.event, parsed.data);
        }
        if (parsed.event === 'done' && !completed) {
          completed = true;
          resolve(parsed.data);
        }
        boundaryIndex = buffer.indexOf('\n\n');
      }
    });
  });
}

module.exports = {
  requestSse,
};
