-- Auto-generated seed script: extra products for demo

USE smart_home_ai;

SET FOREIGN_KEY_CHECKS=0;

INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, 'Aqara');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, 'BroadLink');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, 'SONOFF');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, 'SwitchBot');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, 'Yeelight');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, '欧瑞博');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, '米家');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, '萤石');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, '飞利浦Hue');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (1, '鹿客');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (2, 'Aqara');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (2, 'SONOFF');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (2, '欧瑞博');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (2, '涂鸦Tuya');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (2, '米家');
INSERT IGNORE INTO brands (merchant_id, name) VALUES (2, '萤石');

INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '传感器', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '场景面板', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '智能开关', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '智能插座', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '智能摄像头', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '智能门锁', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '照明灯具', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '空调伴侣', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '窗帘电机', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (1, '网关中枢', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 1, '门窗传感器', p.id FROM categories p
WHERE p.merchant_id=1 AND p.name='传感器' LIMIT 1;
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 1, '温湿度传感器', p.id FROM categories p
WHERE p.merchant_id=1 AND p.name='传感器' LIMIT 1;
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 1, '烟雾/燃气报警', p.id FROM categories p
WHERE p.merchant_id=1 AND p.name='传感器' LIMIT 1;
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 1, '智能音箱', p.id FROM categories p
WHERE p.merchant_id=1 AND p.name='网关中枢' LIMIT 1;
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '传感器', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '场景面板', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '智能开关', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '智能插座', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '智能摄像头', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '智能门锁', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '照明灯具', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '空调伴侣', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '窗帘电机', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id) VALUES (2, '网关中枢', NULL);
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 2, '门窗传感器', p.id FROM categories p
WHERE p.merchant_id=2 AND p.name='传感器' LIMIT 1;
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 2, '温湿度传感器', p.id FROM categories p
WHERE p.merchant_id=2 AND p.name='传感器' LIMIT 1;
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 2, '烟雾/燃气报警', p.id FROM categories p
WHERE p.merchant_id=2 AND p.name='传感器' LIMIT 1;
INSERT IGNORE INTO categories (merchant_id, name, parent_id)
SELECT 2, '智能音箱', p.id FROM categories p
WHERE p.merchant_id=2 AND p.name='网关中枢' LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 网关 M3', 'HUB-M3', '多协议网关，支持Matter与Zigbee桥接，适合作为全屋中枢。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='网关中枢'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 网关 M3')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-HUB-M3', JSON_OBJECT('protocol', 'matter+zigbee', 'power', 'Type-C'), 399.00, 30, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 网关 M3'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/001.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 网关 M3'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 P2', 'DWS-P2', '支持Matter over Thread，门窗状态检测，联动灯光/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 P2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-P2', JSON_OBJECT('protocol', 'thread', 'battery', 'CR2450'), 129.00, 80, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 P2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/002.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 P2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 H1 1键', 'WS-EUK01', '支持Zigbee，1键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 H1 1键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-H1-1G-WHITE-ZB', JSON_OBJECT('gang', '1', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 129.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 H1 1键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/003.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 H1 1键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 H1 2键', 'WS-EUK02', '支持Zigbee，2键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 H1 2键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-H1-2G-WHITE-ZB', JSON_OBJECT('gang', '2', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 179.00, 50, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 H1 2键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/004.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 H1 2键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 H1 3键', 'WS-EUK03', '支持Zigbee，3键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 H1 3键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-H1-3G-WHITE-ZB', JSON_OBJECT('gang', '3', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 229.00, 40, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 H1 3键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/005.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 H1 3键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 D1 1键', 'WS-K01', '支持Zigbee，1键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 D1 1键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-D1-1G-WHITE-ZB', JSON_OBJECT('gang', '1', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 129.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 D1 1键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/006.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 D1 1键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 D1 2键', 'WS-K02', '支持Zigbee，2键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 D1 2键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-D1-2G-WHITE-ZB', JSON_OBJECT('gang', '2', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 179.00, 50, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 D1 2键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/007.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 D1 2键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 D1 3键', 'WS-K03', '支持Zigbee，3键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 D1 3键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-D1-3G-WHITE-ZB', JSON_OBJECT('gang', '3', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 229.00, 40, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 D1 3键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/008.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 D1 3键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 E1 1键', 'WS-E101', '支持Zigbee，1键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 E1 1键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-E1-1G-WHITE-ZB', JSON_OBJECT('gang', '1', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 129.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 E1 1键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/009.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 E1 1键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 E1 2键', 'WS-E102', '支持Zigbee，2键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 E1 2键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-E1-2G-WHITE-ZB', JSON_OBJECT('gang', '2', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 179.00, 50, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 E1 2键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/010.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 E1 2键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 E1 3键', 'WS-E103', '支持Zigbee，3键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 E1 3键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-E1-3G-WHITE-ZB', JSON_OBJECT('gang', '3', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 229.00, 40, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 E1 3键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/011.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 E1 3键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 S1E 1键', 'S1E01', '支持Zigbee，1键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 S1E 1键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-S1E-1G-WHITE-ZB', JSON_OBJECT('gang', '1', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 129.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 S1E 1键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/012.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 S1E 1键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 S1E 2键', 'S1E02', '支持Zigbee，2键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 S1E 2键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-S1E-2G-WHITE-ZB', JSON_OBJECT('gang', '2', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 179.00, 50, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 S1E 2键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/013.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 S1E 2键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能墙壁开关 S1E 3键', 'S1E03', '支持Zigbee，3键控制，适合客厅/卧室灯光控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能墙壁开关 S1E 3键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-S1E-3G-WHITE-ZB', JSON_OBJECT('gang', '3', 'color', 'white', 'protocol', 'zigbee', 'wire', 'single_fire'), 229.00, 40, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 S1E 3键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/014.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能墙壁开关 S1E 3键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Yeelight 智能吸顶灯 Pro 50cm', 'YLXD-50cm', '调光调色，适合客厅/卧室，支持情景联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Yeelight'
  AND c.merchant_id=1 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Yeelight 智能吸顶灯 Pro 50cm')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-YL-CEIL-PRO-50CM', JSON_OBJECT('size', '50cm', 'temp', '2700-6500K'), 399.00, 25, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能吸顶灯 Pro 50cm'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/015.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能吸顶灯 Pro 50cm'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Yeelight 智能吸顶灯 Pro 60cm', 'YLXD-60cm', '调光调色，适合客厅/卧室，支持情景联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Yeelight'
  AND c.merchant_id=1 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Yeelight 智能吸顶灯 Pro 60cm')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-YL-CEIL-PRO-60CM', JSON_OBJECT('size', '60cm', 'temp', '2700-6500K'), 499.00, 25, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能吸顶灯 Pro 60cm'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/016.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能吸顶灯 Pro 60cm'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Yeelight 智能吸顶灯 Pro 70cm', 'YLXD-70cm', '调光调色，适合客厅/卧室，支持情景联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Yeelight'
  AND c.merchant_id=1 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Yeelight 智能吸顶灯 Pro 70cm')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-YL-CEIL-PRO-70CM', JSON_OBJECT('size', '70cm', 'temp', '2700-6500K'), 599.00, 25, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能吸顶灯 Pro 70cm'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/017.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能吸顶灯 Pro 70cm'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Yeelight 智能灯带1m', 'YL-灯带1m', '适合氛围照明，可与传感器/开关联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Yeelight'
  AND c.merchant_id=1 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Yeelight 智能灯带1m')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-YL-灯带1M', JSON_OBJECT('type', '灯带1m', 'protocol', 'wifi'), 99.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能灯带1m'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/018.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能灯带1m'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Yeelight 智能灯带2m', 'YL-灯带2m', '适合氛围照明，可与传感器/开关联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Yeelight'
  AND c.merchant_id=1 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Yeelight 智能灯带2m')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-YL-灯带2M', JSON_OBJECT('type', '灯带2m', 'protocol', 'wifi'), 169.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能灯带2m'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/019.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能灯带2m'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Yeelight 智能筒灯', 'YL-筒灯', '适合氛围照明，可与传感器/开关联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Yeelight'
  AND c.merchant_id=1 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Yeelight 智能筒灯')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-YL-筒灯', JSON_OBJECT('type', '筒灯', 'protocol', 'wifi'), 69.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能筒灯'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/020.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能筒灯'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Yeelight 智能射灯', 'YL-射灯', '适合氛围照明，可与传感器/开关联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Yeelight'
  AND c.merchant_id=1 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Yeelight 智能射灯')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-YL-射灯', JSON_OBJECT('type', '射灯', 'protocol', 'wifi'), 79.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能射灯'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/021.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Yeelight 智能射灯'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 人体传感器 2', 'MJ-RS02', '人体移动+照度感应，适合走廊/卫生间。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 人体传感器 2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-MJ-RS02', JSON_OBJECT('feature', 'motion+lux', 'battery', 'CR2450'), 79.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 人体传感器 2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/022.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 人体传感器 2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 温湿度传感器 2', 'MJ-WS02', '温湿度监测，联动空调/加湿器。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 温湿度传感器 2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-MJ-WS02', JSON_OBJECT('feature', 'temp+hum', 'battery', 'CR2032'), 69.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 温湿度传感器 2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/023.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 温湿度传感器 2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 烟雾报警器', 'SD-S01', '烟雾检测，支持声光报警与联动推送。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='烟雾/燃气报警'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 烟雾报警器')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-SD-S01', JSON_OBJECT('feature', 'smoke', 'power', 'battery'), 199.00, 40, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 烟雾报警器'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/024.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 烟雾报警器'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 水浸传感器', 'WLD-S01', '漏水检测，适合厨房/卫生间。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 水浸传感器')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-WLD-S01', JSON_OBJECT('feature', 'leak', 'battery', 'CR2032'), 129.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 水浸传感器'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/025.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 水浸传感器'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能窗帘电机 E1', 'CM-M01', '适配多种轨道，支持语音与定时开合。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='窗帘电机'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能窗帘电机 E1')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-CURTAIN-E1-RAIL', JSON_OBJECT('track', 'rail', 'protocol', 'zigbee', 'load', '<=50kg'), 699.00, 15, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能窗帘电机 E1'
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-CURTAIN-E1-ROD', JSON_OBJECT('track', 'rod', 'protocol', 'zigbee', 'load', '<=50kg'), 729.00, 10, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能窗帘电机 E1'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/026.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能窗帘电机 E1'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '鹿客 智能门锁 S50', 'LK-S50', '指纹+密码+NFC，支持临时密码，适合出租房。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='鹿客'
  AND c.merchant_id=1 AND c.name='智能门锁'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='鹿客 智能门锁 S50')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-LK-S50', JSON_OBJECT('unlock', 'fingerprint+code', 'wifi', 'optional'), 1099.00, 10, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='鹿客 智能门锁 S50'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/027.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='鹿客 智能门锁 S50'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 智能门锁 1S', 'MJ-DL01S', '指纹识别，支持蓝牙解锁，门未关提醒。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='智能门锁'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 智能门锁 1S')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-MJ-DL01S', JSON_OBJECT('unlock', 'fingerprint+code', 'wifi', 'optional'), 1299.00, 8, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能门锁 1S'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/028.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能门锁 1S'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 C6N 云台摄像机', 'EZ-C6N', '1080P云台，移动侦测，适合客厅/看护。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 C6N 云台摄像机')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-C6N', JSON_OBJECT('resolution', '1080P', 'storage', 'cloud+sd'), 199.00, 30, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 C6N 云台摄像机'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/029.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 C6N 云台摄像机'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 C8W 4MP 室外摄像机', 'EZ-C8W', '室外防水，夜视，支持人形侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 C8W 4MP 室外摄像机')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-C8W', JSON_OBJECT('resolution', '4MP', 'storage', 'cloud+sd'), 399.00, 20, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 C8W 4MP 室外摄像机'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/030.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 C8W 4MP 室外摄像机'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'SwitchBot 窗帘机器人 2', 'SB-CUR2', '免布线改造窗帘，适合租房。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='SwitchBot'
  AND c.merchant_id=1 AND c.name='窗帘电机'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='SwitchBot 窗帘机器人 2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-SB-CUR2', JSON_OBJECT('mount', 'clip', 'battery', 'rechargeable'), 699.00, 12, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SwitchBot 窗帘机器人 2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/031.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SwitchBot 窗帘机器人 2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'SONOFF S26 智能插座', 'S26R2', 'WiFi插座，支持定时与电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='SONOFF'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='SONOFF S26 智能插座')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-S26R2', JSON_OBJECT('protocol', 'wifi', 'power', '10A'), 59.00, 200, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF S26 智能插座'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/032.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF S26 智能插座'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '欧瑞博 MixPad S', 'MP-S', '墙面中控屏，支持多场景一键控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='欧瑞博'
  AND c.merchant_id=1 AND c.name='场景面板'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='欧瑞博 MixPad S')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-ORV-MP-S', JSON_OBJECT('screen', '4inch', 'protocol', 'wifi'), 1299.00, 6, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 MixPad S'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/033.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 MixPad S'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, 'SONOFF 传感器 测试款1', 'M2-SO-01', '商家2演示数据：传感器，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='SONOFF'
  AND c.merchant_id=2 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='SONOFF 传感器 测试款1')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-SO-01', JSON_OBJECT('type', '传感器', 'demo', 'm2'), 104.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='SONOFF 传感器 测试款1'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/034.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='SONOFF 传感器 测试款1'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '萤石 网关中枢 测试款2', 'M2-萤石-02', '商家2演示数据：网关中枢，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='萤石'
  AND c.merchant_id=2 AND c.name='网关中枢'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='萤石 网关中枢 测试款2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-萤石-02', JSON_OBJECT('type', '网关中枢', 'demo', 'm2'), 109.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='萤石 网关中枢 测试款2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/035.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='萤石 网关中枢 测试款2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '欧瑞博 照明灯具 测试款3', 'M2-欧瑞-03', '商家2演示数据：照明灯具，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='欧瑞博'
  AND c.merchant_id=2 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='欧瑞博 照明灯具 测试款3')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-欧瑞-03', JSON_OBJECT('type', '照明灯具', 'demo', 'm2'), 114.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='欧瑞博 照明灯具 测试款3'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/036.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='欧瑞博 照明灯具 测试款3'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '米家 智能插座 测试款4', 'M2-米家-04', '商家2演示数据：智能插座，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='米家'
  AND c.merchant_id=2 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='米家 智能插座 测试款4')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-米家-04', JSON_OBJECT('type', '智能插座', 'demo', 'm2'), 119.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 智能插座 测试款4'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/037.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 智能插座 测试款4'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '欧瑞博 传感器 测试款5', 'M2-欧瑞-05', '商家2演示数据：传感器，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='欧瑞博'
  AND c.merchant_id=2 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='欧瑞博 传感器 测试款5')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-欧瑞-05', JSON_OBJECT('type', '传感器', 'demo', 'm2'), 124.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='欧瑞博 传感器 测试款5'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/038.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='欧瑞博 传感器 测试款5'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, 'Aqara 智能摄像头 测试款6', 'M2-Aq-06', '商家2演示数据：智能摄像头，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='Aqara'
  AND c.merchant_id=2 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='Aqara 智能摄像头 测试款6')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-AQ-06', JSON_OBJECT('type', '智能摄像头', 'demo', 'm2'), 129.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='Aqara 智能摄像头 测试款6'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/039.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='Aqara 智能摄像头 测试款6'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, 'SONOFF 照明灯具 测试款7', 'M2-SO-07', '商家2演示数据：照明灯具，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='SONOFF'
  AND c.merchant_id=2 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='SONOFF 照明灯具 测试款7')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-SO-07', JSON_OBJECT('type', '照明灯具', 'demo', 'm2'), 134.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='SONOFF 照明灯具 测试款7'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/040.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='SONOFF 照明灯具 测试款7'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '涂鸦Tuya 传感器 测试款8', 'M2-涂鸦-08', '商家2演示数据：传感器，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='涂鸦Tuya'
  AND c.merchant_id=2 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='涂鸦Tuya 传感器 测试款8')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-涂鸦-08', JSON_OBJECT('type', '传感器', 'demo', 'm2'), 139.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款8'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/041.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款8'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '涂鸦Tuya 智能插座 测试款9', 'M2-涂鸦-09', '商家2演示数据：智能插座，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='涂鸦Tuya'
  AND c.merchant_id=2 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='涂鸦Tuya 智能插座 测试款9')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-涂鸦-09', JSON_OBJECT('type', '智能插座', 'demo', 'm2'), 144.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 智能插座 测试款9'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/042.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 智能插座 测试款9'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, 'Aqara 智能摄像头 测试款10', 'M2-Aq-10', '商家2演示数据：智能摄像头，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='Aqara'
  AND c.merchant_id=2 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='Aqara 智能摄像头 测试款10')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-AQ-10', JSON_OBJECT('type', '智能摄像头', 'demo', 'm2'), 149.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='Aqara 智能摄像头 测试款10'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/043.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='Aqara 智能摄像头 测试款10'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '米家 智能开关 测试款11', 'M2-米家-11', '商家2演示数据：智能开关，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='米家'
  AND c.merchant_id=2 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='米家 智能开关 测试款11')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-米家-11', JSON_OBJECT('type', '智能开关', 'demo', 'm2'), 154.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 智能开关 测试款11'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/044.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 智能开关 测试款11'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '涂鸦Tuya 照明灯具 测试款12', 'M2-涂鸦-12', '商家2演示数据：照明灯具，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='涂鸦Tuya'
  AND c.merchant_id=2 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='涂鸦Tuya 照明灯具 测试款12')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-涂鸦-12', JSON_OBJECT('type', '照明灯具', 'demo', 'm2'), 159.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 照明灯具 测试款12'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/045.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 照明灯具 测试款12'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '米家 照明灯具 测试款13', 'M2-米家-13', '商家2演示数据：照明灯具，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='米家'
  AND c.merchant_id=2 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='米家 照明灯具 测试款13')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-米家-13', JSON_OBJECT('type', '照明灯具', 'demo', 'm2'), 164.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 照明灯具 测试款13'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/046.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 照明灯具 测试款13'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '米家 智能摄像头 测试款14', 'M2-米家-14', '商家2演示数据：智能摄像头，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='米家'
  AND c.merchant_id=2 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='米家 智能摄像头 测试款14')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-米家-14', JSON_OBJECT('type', '智能摄像头', 'demo', 'm2'), 169.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 智能摄像头 测试款14'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/047.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='米家 智能摄像头 测试款14'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '涂鸦Tuya 传感器 测试款15', 'M2-涂鸦-15', '商家2演示数据：传感器，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='涂鸦Tuya'
  AND c.merchant_id=2 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='涂鸦Tuya 传感器 测试款15')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-涂鸦-15', JSON_OBJECT('type', '传感器', 'demo', 'm2'), 174.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款15'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/048.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款15'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '萤石 智能开关 测试款16', 'M2-萤石-16', '商家2演示数据：智能开关，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='萤石'
  AND c.merchant_id=2 AND c.name='智能开关'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='萤石 智能开关 测试款16')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-萤石-16', JSON_OBJECT('type', '智能开关', 'demo', 'm2'), 179.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='萤石 智能开关 测试款16'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/049.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='萤石 智能开关 测试款16'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, 'Aqara 照明灯具 测试款17', 'M2-Aq-17', '商家2演示数据：照明灯具，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='Aqara'
  AND c.merchant_id=2 AND c.name='照明灯具'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='Aqara 照明灯具 测试款17')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-AQ-17', JSON_OBJECT('type', '照明灯具', 'demo', 'm2'), 184.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='Aqara 照明灯具 测试款17'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/050.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='Aqara 照明灯具 测试款17'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '涂鸦Tuya 传感器 测试款18', 'M2-涂鸦-18', '商家2演示数据：传感器，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='涂鸦Tuya'
  AND c.merchant_id=2 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='涂鸦Tuya 传感器 测试款18')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-涂鸦-18', JSON_OBJECT('type', '传感器', 'demo', 'm2'), 189.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款18'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/051.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款18'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '涂鸦Tuya 传感器 测试款19', 'M2-涂鸦-19', '商家2演示数据：传感器，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='涂鸦Tuya'
  AND c.merchant_id=2 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='涂鸦Tuya 传感器 测试款19')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-涂鸦-19', JSON_OBJECT('type', '传感器', 'demo', 'm2'), 194.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款19'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/052.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 传感器 测试款19'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 2, b.id, c.id, '涂鸦Tuya 网关中枢 测试款20', 'M2-涂鸦-20', '商家2演示数据：网关中枢，用于多商家隔离测试。', 1
FROM brands b, categories c
WHERE b.merchant_id=2 AND b.name='涂鸦Tuya'
  AND c.merchant_id=2 AND c.name='网关中枢'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=2 AND p.name='涂鸦Tuya 网关中枢 测试款20')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-M2-涂鸦-20', JSON_OBJECT('type', '网关中枢', 'demo', 'm2'), 199.00, 50, 1
FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 网关中枢 测试款20'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/053.jpg', 1 FROM products pr
WHERE pr.merchant_id=2 AND pr.name='涂鸦Tuya 网关中枢 测试款20'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 空调伴侣 Pro', 'MJ-AC-Pro', '红外控制空调，支持定时与联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='空调伴侣'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 空调伴侣 Pro')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-MJ-AC-PRO', JSON_OBJECT('protocol', 'wifi', 'ir', 'yes'), 129.00, 80, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 空调伴侣 Pro'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/054.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 空调伴侣 Pro'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 空调伴侣 2', 'MJ-AC-2', '红外控制空调，支持定时与联动。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='空调伴侣'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 空调伴侣 2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-MJ-AC-2', JSON_OBJECT('protocol', 'wifi', 'ir', 'yes'), 99.00, 80, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 空调伴侣 2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/055.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 空调伴侣 2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '小爱音箱 Play', 'MJ-SPK-PLAY', '语音中枢，支持场景控制。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='智能音箱'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='小爱音箱 Play')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-MJ-SPK-PLAY', JSON_OBJECT('mic', 'far-field', 'protocol', 'wifi'), 169.00, 40, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='小爱音箱 Play'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/056.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='小爱音箱 Play'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 网关 E1', 'HUB-E1', '小巧USB网关，支持Zigbee设备接入。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='网关中枢'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 网关 E1')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-HUB-E1', JSON_OBJECT('protocol', 'zigbee', 'power', 'USB'), 199.00, 50, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 网关 E1'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/057.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 网关 E1'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 智能插座 1代', '米家-PLUG-1', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 智能插座 1代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-米家-PLUG-1', JSON_OBJECT('protocol', 'wifi', 'metering', 'no'), 59.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 1代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/058.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 1代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 智能插座 2代', '米家-PLUG-2', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 智能插座 2代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-米家-PLUG-2', JSON_OBJECT('protocol', 'wifi', 'metering', 'yes'), 69.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 2代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/059.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 2代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 智能插座 3代', '米家-PLUG-3', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 智能插座 3代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-米家-PLUG-3', JSON_OBJECT('protocol', 'wifi', 'metering', 'no'), 79.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 3代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/060.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 3代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '米家 智能插座 4代', '米家-PLUG-4', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='米家'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='米家 智能插座 4代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-米家-PLUG-4', JSON_OBJECT('protocol', 'wifi', 'metering', 'yes'), 89.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 4代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/061.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='米家 智能插座 4代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能插座 1代', 'Aq-PLUG-1', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能插座 1代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-PLUG-1', JSON_OBJECT('protocol', 'wifi', 'metering', 'no'), 59.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 1代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/062.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 1代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能插座 2代', 'Aq-PLUG-2', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能插座 2代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-PLUG-2', JSON_OBJECT('protocol', 'wifi', 'metering', 'yes'), 69.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 2代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/063.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 2代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能插座 3代', 'Aq-PLUG-3', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能插座 3代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-PLUG-3', JSON_OBJECT('protocol', 'wifi', 'metering', 'no'), 79.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 3代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/064.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 3代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 智能插座 4代', 'Aq-PLUG-4', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 智能插座 4代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-PLUG-4', JSON_OBJECT('protocol', 'wifi', 'metering', 'yes'), 89.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 4代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/065.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 智能插座 4代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'SONOFF 智能插座 1代', 'SO-PLUG-1', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='SONOFF'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='SONOFF 智能插座 1代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-SO-PLUG-1', JSON_OBJECT('protocol', 'wifi', 'metering', 'no'), 59.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 1代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/066.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 1代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'SONOFF 智能插座 2代', 'SO-PLUG-2', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='SONOFF'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='SONOFF 智能插座 2代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-SO-PLUG-2', JSON_OBJECT('protocol', 'wifi', 'metering', 'yes'), 69.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 2代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/067.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 2代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'SONOFF 智能插座 3代', 'SO-PLUG-3', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='SONOFF'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='SONOFF 智能插座 3代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-SO-PLUG-3', JSON_OBJECT('protocol', 'wifi', 'metering', 'no'), 79.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 3代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/068.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 3代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'SONOFF 智能插座 4代', 'SO-PLUG-4', '支持定时/远程控制，部分型号支持电量统计。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='SONOFF'
  AND c.merchant_id=1 AND c.name='智能插座'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='SONOFF 智能插座 4代')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-SO-PLUG-4', JSON_OBJECT('protocol', 'wifi', 'metering', 'yes'), 89.00, 150, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 4代'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/069.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='SONOFF 智能插座 4代'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T1', 'AQ-MOT-1', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T1')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-1', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 84.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T1'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/070.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T1'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T2', 'AQ-MOT-2', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-2', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 89.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/071.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T3', 'AQ-MOT-3', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T3')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-3', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 94.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T3'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/072.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T3'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T4', 'AQ-MOT-4', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T4')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-4', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 99.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T4'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/073.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T4'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T5', 'AQ-MOT-5', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T5')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-5', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 104.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T5'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/074.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T5'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T6', 'AQ-MOT-6', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T6')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-6', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 109.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T6'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/075.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T6'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T7', 'AQ-MOT-7', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T7')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-7', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 114.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T7'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/076.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T7'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 人体传感器 T8', 'AQ-MOT-8', '人体移动检测，适合自动开灯/安防。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 人体传感器 T8')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-MOT-8', JSON_OBJECT('feature', 'motion', 'battery', 'CR2450'), 119.00, 100, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T8'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/077.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 人体传感器 T8'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T1', 'AQ-DWS-1', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T1')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-1', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 102.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T1'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/078.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T1'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T2', 'AQ-DWS-2', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-2', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 105.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/079.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T3', 'AQ-DWS-3', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T3')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-3', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 108.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T3'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/080.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T3'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T4', 'AQ-DWS-4', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T4')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-4', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 111.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T4'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/081.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T4'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T5', 'AQ-DWS-5', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T5')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-5', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 114.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T5'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/082.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T5'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T6', 'AQ-DWS-6', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T6')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-6', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 117.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T6'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/083.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T6'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T7', 'AQ-DWS-7', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T7')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-7', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 120.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T7'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/084.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T7'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 门窗传感器 T8', 'AQ-DWS-8', '门窗开合检测，支持联动报警。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='门窗传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 门窗传感器 T8')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-DWS-8', JSON_OBJECT('feature', 'door', 'battery', 'CR2032'), 123.00, 120, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T8'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/085.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 门窗传感器 T8'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 温湿度传感器 T1', 'AQ-TH-1', '温湿度监测，可联动空调/地暖。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='温湿度传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 温湿度传感器 T1')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-TH-1', JSON_OBJECT('feature', 'temp+hum', 'protocol', 'zigbee'), 73.00, 90, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T1'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/086.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T1'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 温湿度传感器 T2', 'AQ-TH-2', '温湿度监测，可联动空调/地暖。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='温湿度传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 温湿度传感器 T2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-TH-2', JSON_OBJECT('feature', 'temp+hum', 'protocol', 'zigbee'), 77.00, 90, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/087.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 温湿度传感器 T3', 'AQ-TH-3', '温湿度监测，可联动空调/地暖。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='温湿度传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 温湿度传感器 T3')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-TH-3', JSON_OBJECT('feature', 'temp+hum', 'protocol', 'zigbee'), 81.00, 90, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T3'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/088.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T3'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 温湿度传感器 T4', 'AQ-TH-4', '温湿度监测，可联动空调/地暖。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='温湿度传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 温湿度传感器 T4')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-TH-4', JSON_OBJECT('feature', 'temp+hum', 'protocol', 'zigbee'), 85.00, 90, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T4'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/089.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T4'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 温湿度传感器 T5', 'AQ-TH-5', '温湿度监测，可联动空调/地暖。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='温湿度传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 温湿度传感器 T5')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-TH-5', JSON_OBJECT('feature', 'temp+hum', 'protocol', 'zigbee'), 89.00, 90, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T5'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/090.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T5'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, 'Aqara 温湿度传感器 T6', 'AQ-TH-6', '温湿度监测，可联动空调/地暖。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='Aqara'
  AND c.merchant_id=1 AND c.name='温湿度传感器'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='Aqara 温湿度传感器 T6')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-AQ-TH-6', JSON_OBJECT('feature', 'temp+hum', 'protocol', 'zigbee'), 93.00, 90, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T6'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/091.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='Aqara 温湿度传感器 T6'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '欧瑞博 场景面板 1键', 'ORV-SP-1', '一键触发场景，适合玄关/床头。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='欧瑞博'
  AND c.merchant_id=1 AND c.name='场景面板'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='欧瑞博 场景面板 1键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-ORV-SP-1', JSON_OBJECT('keys', '1', 'protocol', 'wifi'), 219.00, 35, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 1键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/092.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 1键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '欧瑞博 场景面板 2键', 'ORV-SP-2', '一键触发场景，适合玄关/床头。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='欧瑞博'
  AND c.merchant_id=1 AND c.name='场景面板'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='欧瑞博 场景面板 2键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-ORV-SP-2', JSON_OBJECT('keys', '2', 'protocol', 'wifi'), 239.00, 35, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 2键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/093.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 2键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '欧瑞博 场景面板 3键', 'ORV-SP-3', '一键触发场景，适合玄关/床头。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='欧瑞博'
  AND c.merchant_id=1 AND c.name='场景面板'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='欧瑞博 场景面板 3键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-ORV-SP-3', JSON_OBJECT('keys', '3', 'protocol', 'wifi'), 259.00, 35, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 3键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/094.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 3键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '欧瑞博 场景面板 4键', 'ORV-SP-4', '一键触发场景，适合玄关/床头。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='欧瑞博'
  AND c.merchant_id=1 AND c.name='场景面板'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='欧瑞博 场景面板 4键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-ORV-SP-4', JSON_OBJECT('keys', '4', 'protocol', 'wifi'), 279.00, 35, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 4键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/095.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 4键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '欧瑞博 场景面板 5键', 'ORV-SP-5', '一键触发场景，适合玄关/床头。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='欧瑞博'
  AND c.merchant_id=1 AND c.name='场景面板'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='欧瑞博 场景面板 5键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-ORV-SP-5', JSON_OBJECT('keys', '5', 'protocol', 'wifi'), 299.00, 35, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 5键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/096.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 5键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '欧瑞博 场景面板 6键', 'ORV-SP-6', '一键触发场景，适合玄关/床头。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='欧瑞博'
  AND c.merchant_id=1 AND c.name='场景面板'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='欧瑞博 场景面板 6键')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-ORV-SP-6', JSON_OBJECT('keys', '6', 'protocol', 'wifi'), 319.00, 35, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 6键'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/097.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='欧瑞博 场景面板 6键'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 室内摄像机 Mini 1', 'EZ-MINI-1', '小型室内摄像机，支持移动侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 室内摄像机 Mini 1')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-MINI-1', JSON_OBJECT('resolution', '1080P', 'storage', 'sd'), 159.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 1'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/098.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 1'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 室内摄像机 Mini 2', 'EZ-MINI-2', '小型室内摄像机，支持移动侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 室内摄像机 Mini 2')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-MINI-2', JSON_OBJECT('resolution', '1080P', 'storage', 'sd'), 169.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 2'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/099.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 2'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 室内摄像机 Mini 3', 'EZ-MINI-3', '小型室内摄像机，支持移动侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 室内摄像机 Mini 3')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-MINI-3', JSON_OBJECT('resolution', '1080P', 'storage', 'sd'), 179.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 3'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/100.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 3'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 室内摄像机 Mini 4', 'EZ-MINI-4', '小型室内摄像机，支持移动侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 室内摄像机 Mini 4')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-MINI-4', JSON_OBJECT('resolution', '1080P', 'storage', 'sd'), 189.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 4'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/101.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 4'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 室内摄像机 Mini 5', 'EZ-MINI-5', '小型室内摄像机，支持移动侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 室内摄像机 Mini 5')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-MINI-5', JSON_OBJECT('resolution', '1080P', 'storage', 'sd'), 199.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 5'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/102.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 5'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 室内摄像机 Mini 6', 'EZ-MINI-6', '小型室内摄像机，支持移动侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 室内摄像机 Mini 6')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-MINI-6', JSON_OBJECT('resolution', '1080P', 'storage', 'sd'), 209.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 6'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/103.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 6'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

INSERT INTO products (merchant_id, brand_id, category_id, name, model, description, status)
SELECT 1, b.id, c.id, '萤石 室内摄像机 Mini 7', 'EZ-MINI-7', '小型室内摄像机，支持移动侦测。', 1
FROM brands b, categories c
WHERE b.merchant_id=1 AND b.name='萤石'
  AND c.merchant_id=1 AND c.name='智能摄像头'
  AND NOT EXISTS (SELECT 1 FROM products p WHERE p.merchant_id=1 AND p.name='萤石 室内摄像机 Mini 7')
LIMIT 1;
INSERT IGNORE INTO skus (product_id, sku_code, spec, price, stock, status)
SELECT pr.id, 'SKU-EZ-MINI-7', JSON_OBJECT('resolution', '1080P', 'storage', 'sd'), 219.00, 60, 1
FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 7'
LIMIT 1;
INSERT INTO product_images (product_id, url, sort_no)
SELECT pr.id, 'https://example.com/img/104.jpg', 1 FROM products pr
WHERE pr.merchant_id=1 AND pr.name='萤石 室内摄像机 Mini 7'
  AND NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=pr.id)
LIMIT 1;

SET FOREIGN_KEY_CHECKS=1;
