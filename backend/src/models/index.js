const { sequelize } = require('../config/database');

const Merchant = require('./merchant');
const User = require('./user');
const UserAddress = require('./userAddress');
const Brand = require('./brand');
const Category = require('./category');
const Product = require('./product');
const Sku = require('./sku');
const ProductImage = require('./productImage');
const Conversation = require('./conversation');
const Message = require('./message');
const Ticket = require('./ticket');
const Quote = require('./quote');
const QuoteItem = require('./quoteItem');
const Order = require('./order');
const OrderItem = require('./orderItem');

Merchant.hasMany(User, { foreignKey: 'merchant_id', as: 'users' });
User.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });

User.hasMany(UserAddress, { foreignKey: 'user_id', as: 'addresses' });
UserAddress.belongsTo(User, { foreignKey: 'user_id', as: 'user' });

Merchant.hasMany(Brand, { foreignKey: 'merchant_id', as: 'brands' });
Brand.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });

Merchant.hasMany(Category, { foreignKey: 'merchant_id', as: 'categories' });
Category.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });
Category.belongsTo(Category, { foreignKey: 'parent_id', as: 'parent' });
Category.hasMany(Category, { foreignKey: 'parent_id', as: 'children' });

Merchant.hasMany(Product, { foreignKey: 'merchant_id', as: 'products' });
Product.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });
Brand.hasMany(Product, { foreignKey: 'brand_id', as: 'products' });
Product.belongsTo(Brand, { foreignKey: 'brand_id', as: 'brand' });
Category.hasMany(Product, { foreignKey: 'category_id', as: 'products' });
Product.belongsTo(Category, { foreignKey: 'category_id', as: 'category' });

Product.hasMany(Sku, { foreignKey: 'product_id', as: 'skus' });
Sku.belongsTo(Product, { foreignKey: 'product_id', as: 'product' });

Product.hasMany(ProductImage, { foreignKey: 'product_id', as: 'images' });
ProductImage.belongsTo(Product, { foreignKey: 'product_id', as: 'product' });

Merchant.hasMany(Conversation, { foreignKey: 'merchant_id', as: 'conversations' });
Conversation.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });
User.hasMany(Conversation, { foreignKey: 'user_id', as: 'customer_conversations' });
Conversation.belongsTo(User, { foreignKey: 'user_id', as: 'customer' });

Conversation.hasMany(Message, { foreignKey: 'conversation_id', as: 'messages' });
Message.belongsTo(Conversation, { foreignKey: 'conversation_id', as: 'conversation' });

Conversation.hasMany(Ticket, { foreignKey: 'conversation_id', as: 'tickets' });
Ticket.belongsTo(Conversation, { foreignKey: 'conversation_id', as: 'conversation' });
Merchant.hasMany(Ticket, { foreignKey: 'merchant_id', as: 'tickets' });
Ticket.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });
User.hasMany(Ticket, { foreignKey: 'assigned_to', as: 'assigned_tickets' });
Ticket.belongsTo(User, { foreignKey: 'assigned_to', as: 'assignee' });

Merchant.hasMany(Quote, { foreignKey: 'merchant_id', as: 'quotes' });
Quote.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });
User.hasMany(Quote, { foreignKey: 'user_id', as: 'quotes' });
Quote.belongsTo(User, { foreignKey: 'user_id', as: 'customer' });
Conversation.hasMany(Quote, { foreignKey: 'conversation_id', as: 'quotes' });
Quote.belongsTo(Conversation, { foreignKey: 'conversation_id', as: 'conversation' });
Ticket.hasMany(Quote, { foreignKey: 'ticket_id', as: 'quotes' });
Quote.belongsTo(Ticket, { foreignKey: 'ticket_id', as: 'ticket' });

Quote.hasMany(QuoteItem, { foreignKey: 'quote_id', as: 'items' });
QuoteItem.belongsTo(Quote, { foreignKey: 'quote_id', as: 'quote' });
Sku.hasMany(QuoteItem, { foreignKey: 'sku_id', as: 'quote_items' });
QuoteItem.belongsTo(Sku, { foreignKey: 'sku_id', as: 'sku' });

Merchant.hasMany(Order, { foreignKey: 'merchant_id', as: 'orders' });
Order.belongsTo(Merchant, { foreignKey: 'merchant_id', as: 'merchant' });
User.hasMany(Order, { foreignKey: 'user_id', as: 'orders' });
Order.belongsTo(User, { foreignKey: 'user_id', as: 'customer' });
Quote.hasMany(Order, { foreignKey: 'quote_id', as: 'orders' });
Order.belongsTo(Quote, { foreignKey: 'quote_id', as: 'quote' });

Order.hasMany(OrderItem, { foreignKey: 'order_id', as: 'items' });
OrderItem.belongsTo(Order, { foreignKey: 'order_id', as: 'order' });
Sku.hasMany(OrderItem, { foreignKey: 'sku_id', as: 'order_items' });
OrderItem.belongsTo(Sku, { foreignKey: 'sku_id', as: 'sku' });

module.exports = {
  sequelize,
  Merchant,
  User,
  UserAddress,
  Brand,
  Category,
  Product,
  Sku,
  ProductImage,
  Conversation,
  Message,
  Ticket,
  Quote,
  QuoteItem,
  Order,
  OrderItem
};
