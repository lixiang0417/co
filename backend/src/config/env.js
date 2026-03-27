require('dotenv').config();

module.exports = {
  port: Number(process.env.PORT || 3000),
  nodeEnv: process.env.NODE_ENV || 'development',
  jwtSecret: process.env.JWT_SECRET || 'smart-home-ai-demo-secret-change-me',
  db: {
    host: process.env.DB_HOST || '127.0.0.1',
    port: Number(process.env.DB_PORT || 3306),
    name: process.env.DB_NAME || 'smart_home_ai',
    user: process.env.DB_USER || 'root',
    password: process.env.DB_PASSWORD || 'MySQL@123456',
    logging: String(process.env.DB_LOGGING || 'false') === 'true'
  },
  ai: {
    enabled: String(process.env.AI_ENABLED || 'true') === 'true',
    autoReply: String(process.env.AI_AUTO_REPLY || 'true') === 'true',
    autoCreateTicket: String(process.env.AI_AUTO_CREATE_TICKET || 'true') === 'true',
    baseUrl: process.env.AI_SERVICE_BASE_URL || 'http://127.0.0.1:8001',
    timeout: Number(process.env.AI_SERVICE_TIMEOUT || 65000)
  }
};
