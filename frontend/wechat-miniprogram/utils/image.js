const { baseUrl } = require('./config');

const PLACEHOLDER_PRODUCT_IMAGE = '/assets/placeholder-product.png';
const PRODUCT_IMAGE_ASSETS = {
  switch: '/assets/product-images/switch.png',
  light: '/assets/product-images/light.png',
  sensor: '/assets/product-images/sensor.png',
  curtain: '/assets/product-images/curtain.png',
  gateway: '/assets/product-images/gateway.png',
  lock: '/assets/product-images/lock.png',
  camera: '/assets/product-images/camera.png',
  ac: '/assets/product-images/ac.png',
  plug: '/assets/product-images/plug.png',
  speaker: '/assets/product-images/speaker.png',
  panel: '/assets/product-images/panel.png',
  default: '/assets/product-images/default.png',
};

function isDemoImageUrl(url) {
  return /^https?:\/\/(example\.com|placehold\.co)\//i.test(String(url || '').trim());
}

function getProductImageKey(product) {
  const categoryName = product && product.category ? product.category.name : '';
  const text = `${categoryName || ''} ${product && product.name ? product.name : ''} ${product && product.model ? product.model : ''}`.toLowerCase();

  if (text.indexOf('摄像') >= 0 || text.indexOf('camera') >= 0 || text.indexOf('ezviz') >= 0) return 'camera';
  if (text.indexOf('门锁') >= 0 || text.indexOf('lock') >= 0) return 'lock';
  if (text.indexOf('窗帘') >= 0 || text.indexOf('curtain') >= 0) return 'curtain';
  if (text.indexOf('空调') >= 0 || text.indexOf('ac ') >= 0) return 'ac';
  if (text.indexOf('插座') >= 0 || text.indexOf('plug') >= 0) return 'plug';
  if (text.indexOf('音箱') >= 0 || text.indexOf('speaker') >= 0 || text.indexOf('小爱') >= 0) return 'speaker';
  if (text.indexOf('面板') >= 0 || text.indexOf('panel') >= 0 || text.indexOf('s1e') >= 0) return 'panel';
  if (text.indexOf('网关') >= 0 || text.indexOf('gateway') >= 0 || text.indexOf('hub') >= 0) return 'gateway';
  if (text.indexOf('灯') >= 0 || text.indexOf('照明') >= 0 || text.indexOf('light') >= 0 || text.indexOf('yeelight') >= 0) return 'light';
  if (text.indexOf('传感') >= 0 || text.indexOf('sensor') >= 0) return 'sensor';
  if (text.indexOf('开关') >= 0 || text.indexOf('switch') >= 0) return 'switch';

  return 'default';
}

function getProductFallbackImage(product) {
  return PRODUCT_IMAGE_ASSETS[getProductImageKey(product)] || PRODUCT_IMAGE_ASSETS.default;
}

function normalizeImageUrl(url) {
  const value = String(url || '').trim();
  if (!value) return PLACEHOLDER_PRODUCT_IMAGE;

  if (isDemoImageUrl(value)) {
    return PLACEHOLDER_PRODUCT_IMAGE;
  }

  if (value.indexOf('/assets/') === 0) {
    return value;
  }

  if (value.indexOf('assets/') === 0) {
    return `/${value}`;
  }

  if (value.indexOf('/uploads/') === 0 || value.indexOf('/static/') === 0) {
    return `${baseUrl.replace(/\/api\/?$/, '')}${value}`;
  }

  return value;
}

function getProductPreviewImage(product) {
  const image = product && product.images && product.images[0];
  const previewImage = normalizeImageUrl(image && image.url);
  return previewImage === PLACEHOLDER_PRODUCT_IMAGE ? getProductFallbackImage(product) : previewImage;
}

module.exports = {
  PLACEHOLDER_PRODUCT_IMAGE,
  PRODUCT_IMAGE_ASSETS,
  getProductFallbackImage,
  normalizeImageUrl,
  getProductPreviewImage,
};
