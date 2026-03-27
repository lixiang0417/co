const { DataTypes, Model } = require('sequelize');
const { sequelize } = require('../config/database');

class Brand extends Model {}

Brand.init(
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
    name: {
      type: DataTypes.STRING(80),
      allowNull: false
    },
    created_at: {
      type: DataTypes.DATE,
      allowNull: false,
      defaultValue: DataTypes.NOW
    }
  },
  {
    sequelize,
    modelName: 'Brand',
    tableName: 'brands',
    timestamps: false
  }
);

module.exports = Brand;
