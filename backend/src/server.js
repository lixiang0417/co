const config = require('./config/env');
const { connectDatabase } = require('./config/database');
require('./models');
const app = require('./app');

async function bootstrap() {
  try {
    await connectDatabase();
    app.listen(config.port, () => {
      console.log(`[Server] running at http://localhost:${config.port}`);
    });
  } catch (error) {
    console.error('[Bootstrap Error]', error);
    process.exit(1);
  }
}

bootstrap();
