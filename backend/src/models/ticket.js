const { DataTypes, Model } = require('sequelize');
const { sequelize } = require('../config/database');

class Ticket extends Model {}

Ticket.init(
  {
    id: {
      type: DataTypes.BIGINT.UNSIGNED,
      autoIncrement: true,
      primaryKey: true
    },
    conversation_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: false
    },
    merchant_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: false
    },
    assigned_to: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: true
    },
    status: {
      type: DataTypes.ENUM('open', 'in_progress', 'resolved', 'closed'),
      allowNull: false,
      defaultValue: 'open'
    },
    reason: {
      type: DataTypes.STRING(255),
      allowNull: true
    },
    payload: {
      type: DataTypes.JSON,
      allowNull: true
    },
    created_at: {
      type: DataTypes.DATE,
      allowNull: false,
      defaultValue: DataTypes.NOW
    },
    updated_at: {
      type: DataTypes.DATE,
      allowNull: false,
      defaultValue: DataTypes.NOW
    }
  },
  {
    sequelize,
    modelName: 'Ticket',
    tableName: 'tickets',
    timestamps: false
  }
);

module.exports = Ticket;
