const { baseUrl } = require('./config');

const PLACEHOLDER_PRODUCT_IMAGE = '/assets/placeholder-product.png';

function normalizeImageUrl(url) {
  const value = String(url || '').trim();
  if (!value) return PLACEHOLDER_PRODUCT_IMAGE;

  if (/^https?:\/\/example\.com\//i.test(value)) {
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
  return normalizeImageUrl(image && image.url);
}

module.exports = {
  PLACEHOLDER_PRODUCT_IMAGE,
  normalizeImageUrl,
  getProductPreviewImage,
};
