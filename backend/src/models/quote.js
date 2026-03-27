const { DataTypes, Model } = require('sequelize');
const { sequelize } = require('../config/database');

class Quote extends Model {}

Quote.init(
  {
    id: {
      type: DataTypes.BIGINT.UNSIGNED,
      autoIncrement: true,
      primaryKey: true
    },
    merchant_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: false
    },
    user_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: false
    },
    conversation_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: true
    },
    ticket_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: true
    },
    status: {
      type: DataTypes.ENUM('draft', 'sent', 'accepted', 'rejected'),
      allowNull: false,
      defaultValue: 'draft'
    },
    total_amount: {
      type: DataTypes.DECIMAL(12, 2),
      allowNull: false,
      defaultValue: 0
    },
    remark: {
      type: DataTypes.STRING(255),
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
    modelName: 'Quote',
    tableName: 'quotes',
    timestamps: false
  }
);

module.exports = Quote;
