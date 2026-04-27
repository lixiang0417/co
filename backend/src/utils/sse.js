function toAsciiJson(data) {
  return JSON.stringify(data).replace(/[\u007f-\uffff]/g, (character) => {
    return `\\u${character.charCodeAt(0).toString(16).padStart(4, '0')}`;
  });
}

function startSse(res) {
  res.status(200);
  res.set({
    'Content-Type': 'text/event-stream; charset=utf-8',
    'Cache-Control': 'no-cache, no-transform',
    Connection: 'keep-alive',
    'X-Accel-Buffering': 'no'
  });
  if (typeof res.flushHeaders === 'function') {
    res.flushHeaders();
  }
}

function sendSse(res, event, data = {}) {
  res.write(`event: ${event}\n`);
  const body = toAsciiJson(data);
  body.split(/\r?\n/).forEach((line) => {
    res.write(`data: ${line}\n`);
  });
  res.write('\n');
}

function endSse(res) {
  if (!res.writableEnded) {
    res.end();
  }
}

module.exports = {
  startSse,
  sendSse,
  endSse
};
