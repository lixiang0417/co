const { Sequelize } = require('sequelize');
const config = require('./env');

const sequelize = new Sequelize(config.db.name, config.db.user, config.db.password, {
  host: config.db.host,
  port: config.db.port,
  dialect: 'mysql',
  timezone: '+08:00',
  logging: config.db.logging ? console.log : false,
  dialectOptions: {
    charset: 'utf8mb4'
  },
  pool: {
    max: 10,
    min: 0,
    idle: 10000,
    acquire: 30000
  },
  define: {
    freezeTableName: true
  }
});

async function connectDatabase() {
  await sequelize.authenticate();
  console.log('[DB] MySQL connected successfully');
}

module.exports = {
  sequelize,
  connectDatabase
};
