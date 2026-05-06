-- =============== 0. 初始化 ===============
DROP DATABASE IF EXISTS smart_home_ai;
CREATE DATABASE smart_home_ai DEFAULT CHARACTER SET utf8mb4 DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE smart_home_ai;

SET FOREIGN_KEY_CHECKS = 0;

-- =============== 1. 商家 ===============
CREATE TABLE merchants (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL,
  contact_name VARCHAR(50) NULL,
  contact_phone VARCHAR(30) NULL,
  address VARCHAR(255) NULL,
  status TINYINT NOT NULL DEFAULT 1 COMMENT '1启用 0禁用',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_merchants_name (name)
) ENGINE=InnoDB;

-- =============== 2. 用户（包含C端客户 & B端员工） ===============
CREATE TABLE users (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NULL COMMENT 'C端客户可为空；B端员工通常绑定商家',
  role ENUM('customer','staff','admin') NOT NULL DEFAULT 'customer',
  nickname VARCHAR(50) NULL,
  phone VARCHAR(30) NULL,
  wechat_openid VARCHAR(64) NULL,
  avatar_url VARCHAR(255) NULL,
  status TINYINT NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_users_merchant (merchant_id),
  KEY idx_users_openid (wechat_openid),
  CONSTRAINT fk_users_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 3. 用户收货/安装地址 ===============
CREATE TABLE user_addresses (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  user_id BIGINT UNSIGNED NOT NULL,
  province VARCHAR(50) NULL,
  city VARCHAR(50) NULL,
  district VARCHAR(50) NULL,
  detail VARCHAR(255) NULL,
  is_default TINYINT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_addr_user (user_id),
  CONSTRAINT fk_addr_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 4. 品牌 ===============
CREATE TABLE brands (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NOT NULL,
  name VARCHAR(80) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_brand_merchant_name (merchant_id, name),
  CONSTRAINT fk_brands_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 5. 品类 ===============
CREATE TABLE categories (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NOT NULL,
  name VARCHAR(80) NOT NULL,
  parent_id BIGINT UNSIGNED NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_cat_merchant_name (merchant_id, name),
  KEY idx_cat_parent (parent_id),
  CONSTRAINT fk_cat_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_cat_parent FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 6. 产品SPU ===============
CREATE TABLE products (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NOT NULL,
  brand_id BIGINT UNSIGNED NOT NULL,
  category_id BIGINT UNSIGNED NOT NULL,
  name VARCHAR(120) NOT NULL,
  model VARCHAR(80) NULL,
  description TEXT NULL,
  status TINYINT NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_prod_merchant (merchant_id),
  KEY idx_prod_brand (brand_id),
  KEY idx_prod_category (category_id),
  FULLTEXT KEY ft_prod_name_desc (name, description),
  CONSTRAINT fk_prod_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_prod_brand FOREIGN KEY (brand_id) REFERENCES brands(id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_prod_category FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 7. SKU ===============
CREATE TABLE skus (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  product_id BIGINT UNSIGNED NOT NULL,
  sku_code VARCHAR(64) NOT NULL,
  spec JSON NULL COMMENT '如 {"gang":"1","color":"white","protocol":"zigbee"}',
  price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  stock INT NOT NULL DEFAULT 0,
  status TINYINT NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_sku_code (sku_code),
  KEY idx_sku_product (product_id),
  CONSTRAINT fk_sku_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 8. 产品图片 ===============
CREATE TABLE product_images (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  product_id BIGINT UNSIGNED NOT NULL,
  url VARCHAR(255) NOT NULL,
  sort_no INT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_img_product (product_id),
  CONSTRAINT fk_img_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 9. 会话 ===============
CREATE TABLE conversations (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NOT NULL,
  user_id BIGINT UNSIGNED NOT NULL COMMENT '客户',
  status ENUM('active','handoff','closed') NOT NULL DEFAULT 'active',
  is_human_taken_over TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已由商家人工无缝接管',
  summary TEXT NULL COMMENT '可存AI生成的需求摘要',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_conv_merchant (merchant_id),
  KEY idx_conv_user (user_id),
  CONSTRAINT fk_conv_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_conv_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 10. 消息 ===============
CREATE TABLE messages (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  conversation_id BIGINT UNSIGNED NOT NULL,
  sender ENUM('user','ai','staff','system') NOT NULL,
  content TEXT NOT NULL,
  meta JSON NULL COMMENT '如 {intent, confidence, retrieved_docs}',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_msg_conv (conversation_id),
  CONSTRAINT fk_msg_conv FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 11. 工单 ===============
CREATE TABLE tickets (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  conversation_id BIGINT UNSIGNED NOT NULL,
  merchant_id BIGINT UNSIGNED NOT NULL,
  assigned_to BIGINT UNSIGNED NULL COMMENT '分配给哪个员工',
  status ENUM('open','in_progress','resolved','closed') NOT NULL DEFAULT 'open',
  reason VARCHAR(255) NULL COMMENT '触发原因：报价/复杂户型/置信度不足等',
  payload JSON NULL COMMENT '打包：需求信息、AI初步建议、对话摘要等',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_ticket_merchant (merchant_id),
  KEY idx_ticket_assignee (assigned_to),
  CONSTRAINT fk_ticket_conv FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_ticket_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_ticket_assignee FOREIGN KEY (assigned_to) REFERENCES users(id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 12. 方案清单/报价单 ===============
CREATE TABLE quotes (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NOT NULL,
  user_id BIGINT UNSIGNED NOT NULL,
  conversation_id BIGINT UNSIGNED NULL,
  ticket_id BIGINT UNSIGNED NULL,
  status ENUM('draft','sent','accepted','rejected') NOT NULL DEFAULT 'draft',
  total_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  remark VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_quote_merchant (merchant_id),
  KEY idx_quote_user (user_id),
  CONSTRAINT fk_quote_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_quote_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_quote_conv FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_quote_ticket FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 13. 报价单明细 ===============
CREATE TABLE quote_items (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  quote_id BIGINT UNSIGNED NOT NULL,
  sku_id BIGINT UNSIGNED NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  line_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_qi_quote (quote_id),
  CONSTRAINT fk_qi_quote FOREIGN KEY (quote_id) REFERENCES quotes(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_qi_sku FOREIGN KEY (sku_id) REFERENCES skus(id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 14. 订单 ===============
CREATE TABLE orders (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NOT NULL,
  user_id BIGINT UNSIGNED NOT NULL,
  quote_id BIGINT UNSIGNED NULL,
  order_no VARCHAR(40) NOT NULL,
  status ENUM('pending','paid','shipped','installed','completed','canceled') NOT NULL DEFAULT 'pending',
  total_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_order_no (order_no),
  KEY idx_order_merchant (merchant_id),
  KEY idx_order_user (user_id),
  CONSTRAINT fk_order_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_order_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_order_quote FOREIGN KEY (quote_id) REFERENCES quotes(id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 15. 订单明细 ===============
CREATE TABLE order_items (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  order_id BIGINT UNSIGNED NOT NULL,
  sku_id BIGINT UNSIGNED NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  line_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_oi_order (order_id),
  CONSTRAINT fk_oi_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_oi_sku FOREIGN KEY (sku_id) REFERENCES skus(id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =============== 插入：商家 ===============
INSERT INTO merchants (name, contact_name, contact_phone, address) VALUES
('福州智家集成商A', '陈经理', '13800001111', '福建省福州市鼓楼区'),
('厦门全屋智能B', '林经理', '13900002222', '福建省厦门市思明区');

-- =============== 插入：用户 ===============
INSERT INTO users (merchant_id, role, nickname, phone, wechat_openid) VALUES
(1, 'staff', '销售-小张', '18011112222', NULL),
(1, 'staff', '设计-小李', '18033334444', NULL),
(NULL, 'customer', '客户-阿明', '15600001111', 'oWxOpenId_A'),
(NULL, 'customer', '客户-小芳', '15600002222', 'oWxOpenId_B');

-- =============== 插入：地址 ===============
INSERT INTO user_addresses (user_id, province, city, district, detail, is_default) VALUES
(3, '福建省', '福州市', '台江区', 'XX小区 3号楼 1202', 1),
(4, '福建省', '厦门市', '湖里区', 'YY花园 6栋 502', 1);

-- =============== 插入：品牌 ===============
INSERT INTO brands (merchant_id, name) VALUES
(1, 'Aqara'),
(1, 'Yeelight'),
(1, '米家');

-- =============== 插入：品类 ===============
INSERT INTO categories (merchant_id, name, parent_id) VALUES
(1, '智能开关', NULL),
(1, '照明灯具', NULL),
(1, '传感器', NULL),
(1, '窗帘电机', NULL);

-- =============== 插入：产品SPU ===============
INSERT INTO products (merchant_id, brand_id, category_id, name, model, description) VALUES
(1, 1, 1, 'Aqara 智能墙壁开关 H1', 'WS-EUK01', '支持Zigbee，适合单火/零火版本，适用于客厅/卧室主灯控制。'),
(1, 2, 2, 'Yeelight 智能吸顶灯 Pro', 'YLXD50', '支持调光调色，适合20-30㎡空间，可与智能开关联动。'),
(1, 3, 3, '米家 人体传感器2', 'MJ-RS02', '人体移动检测+照度感应，适合走廊/卫生间联动。'),
(1, 1, 4, 'Aqara 智能窗帘电机 E1', 'CM-M01', '适配多种轨道，支持语音控制与定时开合。');

-- =============== 插入：SKU ===============
INSERT INTO skus (product_id, sku_code, spec, price, stock) VALUES
(1, 'SKU-H1-1G-WHITE-ZB', JSON_OBJECT('gang','1','color','white','protocol','zigbee','wire','single_fire'), 129.00, 80),
(1, 'SKU-H1-2G-WHITE-ZB', JSON_OBJECT('gang','2','color','white','protocol','zigbee','wire','single_fire'), 179.00, 60),
(2, 'SKU-YL-CEIL-50CM', JSON_OBJECT('size','50cm','power','60W','temp','2700-6500K'), 399.00, 25),
(3, 'SKU-MJ-MOTION2', JSON_OBJECT('feature','motion+lux','battery','CR2450'), 79.00, 120),
(4, 'SKU-AQ-CURTAIN-E1', JSON_OBJECT('track','rail','protocol','zigbee','load','<=50kg'), 699.00, 15);

-- =============== 插入：产品图片 ===============
INSERT INTO product_images (product_id, url, sort_no) VALUES
(1, 'https://example.com/img/h1_1.jpg', 1),
(2, 'https://example.com/img/ceiling_1.jpg', 1),
(3, 'https://example.com/img/motion2_1.jpg', 1),
(4, 'https://example.com/img/curtain_e1_1.jpg', 1);

-- =============== 插入：会话 + 消息 ===============
INSERT INTO conversations (merchant_id, user_id, status, summary) VALUES
(1, 3, 'handoff', '两房一厅，预算5000左右，想做客厅灯+走廊人体感应联动，询问是否需要零火线。');

INSERT INTO messages (conversation_id, sender, content, meta) VALUES
(1, 'user', '我家两房一厅，预算5000，想做客厅主灯+走廊人体感应开灯，怎么配？', JSON_OBJECT('lang','zh')),
(1, 'ai', '建议客厅使用智能吸顶灯+智能开关，走廊用人体传感器触发开灯。请问家里开关盒是否有零火线？', JSON_OBJECT('intent','recommend','confidence',0.78)),
(1, 'user', '不确定有没有零火线，能直接报价吗？', JSON_OBJECT('lang','zh')),
(1, 'ai', '涉及布线与安装条件，已为你转人工设计师处理报价与方案。', JSON_OBJECT('intent','handoff','confidence',0.55));

-- =============== 插入：工单 ===============
INSERT INTO tickets (conversation_id, merchant_id, assigned_to, status, reason, payload) VALUES
(1, 1, 2, 'open', '客户要求报价且零火不确定', JSON_OBJECT(
  'budget', 5000,
  'house_type', '两房一厅',
  'need', JSON_ARRAY('客厅主灯智能化','走廊人体感应联动'),
  'question', '是否需要零火线，整体报价'
));

-- =============== 插入：报价单 ===============
INSERT INTO quotes (merchant_id, user_id, conversation_id, ticket_id, status, total_amount, remark) VALUES
(1, 3, 1, 1, 'sent', 0.00, '先按基础方案估算，实际以现场布线为准');

INSERT INTO quote_items (quote_id, sku_id, quantity, unit_price, line_amount) VALUES
(1, 2, 2, 179.00, 358.00),
(1, 3, 1, 399.00, 399.00),
(1, 4, 1, 79.00, 79.00);

UPDATE quotes
SET total_amount = (
  SELECT IFNULL(SUM(line_amount),0)
  FROM quote_items
  WHERE quote_id = quotes.id
)
WHERE id = 1;

-- =============== 插入：订单 ===============
INSERT INTO orders (merchant_id, user_id, quote_id, order_no, status, total_amount) VALUES
(1, 3, 1, 'ORD202602240001', 'pending', (SELECT total_amount FROM quotes WHERE id = 1));

INSERT INTO order_items (order_id, sku_id, quantity, unit_price, line_amount)
SELECT 1, sku_id, quantity, unit_price, line_amount
FROM quote_items
WHERE quote_id = 1;

SET FOREIGN_KEY_CHECKS = 1;
