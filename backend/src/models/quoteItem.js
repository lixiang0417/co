const { DataTypes, Model } = require('sequelize');
const { sequelize } = require('../config/database');

class QuoteItem extends Model {}

QuoteItem.init(
  {
    id: {
      type: DataTypes.BIGINT.UNSIGNED,
      autoIncrement: true,
      primaryKey: true
    },
    quote_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: false
    },
    sku_id: {
      type: DataTypes.BIGINT.UNSIGNED,
      allowNull: false
    },
    quantity: {
      type: DataTypes.INTEGER,
      allowNull: false,
      defaultValue: 1
    },
    unit_price: {
      type: DataTypes.DECIMAL(10, 2),
      allowNull: false,
      defaultValue: 0
    },
    line_amount: {
      type: DataTypes.DECIMAL(12, 2),
      allowNull: false,
      defaultValue: 0
    },
    created_at: {
      type: DataTypes.DATE,
      allowNull: false,
      defaultValue: DataTypes.NOW
    }
  },
  {
    sequelize,
    modelName: 'QuoteItem',
    tableName: 'quote_items',
    timestamps: false
  }
);

module.exports = QuoteItem;
