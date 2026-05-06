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

const conversationClients = new Map();

function getConversationClientSet(conversationId) {
  const key = String(conversationId);
  if (!conversationClients.has(key)) {
    conversationClients.set(key, new Set());
  }
  return conversationClients.get(key);
}

function addConversationClient(conversationId, res) {
  const key = String(conversationId);
  const clients = getConversationClientSet(key);
  clients.add(res);

  return () => {
    clients.delete(res);
    if (clients.size === 0) {
      conversationClients.delete(key);
    }
  };
}

function broadcastConversationEvent(conversationId, event, data = {}) {
  const clients = conversationClients.get(String(conversationId));
  if (!clients || clients.size === 0) {
    return;
  }

  for (const client of Array.from(clients)) {
    if (client.writableEnded || client.destroyed) {
      clients.delete(client);
      continue;
    }

    try {
      sendSse(client, event, data);
    } catch (error) {
      clients.delete(client);
    }
  }

  if (clients.size === 0) {
    conversationClients.delete(String(conversationId));
  }
}

module.exports = {
  startSse,
  sendSse,
  endSse,
  addConversationClient,
  broadcastConversationEvent
};
