const { Op, fn, col } = require('sequelize');
const ApiError = require('../utils/ApiError');
const cacheService = require('./cache.service');
const { sequelize, Product, Brand, Category, Sku, ProductImage } = require('../models');

function buildPagination(page, page_size) {
  const current = Math.max(Number(page) || 1, 1);
  const size = Math.min(Math.max(Number(page_size) || 10, 1), 50);
  return {
    current,
    size,
    offset: (current - 1) * size
  };
}

function isTruthyFlag(value) {
  return value === true || value === 1 || value === '1';
}

async function invalidateMerchantProductCache(merchantId) {
  await Promise.all([
    cacheService.invalidatePrefix(`mp:products:${Number(merchantId)}:`),
    cacheService.invalidatePrefix(`mp:categories:${Number(merchantId)}:`),
    cacheService.invalidatePrefix(`mp:product-detail:${Number(merchantId)}:`)
  ]);
}

async function listProducts(params) {
  const merchant_id = Number(params.merchant_id);
  if (!merchant_id) {
    throw new ApiError(400, 'merchant_id 必填');
  }

  const { current, size, offset } = buildPagination(params.page, params.page_size);
  const where = { merchant_id };

  if (params.status !== undefined && params.status !== '') {
    where.status = Number(params.status);
  } else {
    where.status = 1;
  }

  if (params.brand_id) {
    where.brand_id = Number(params.brand_id);
  }

  if (params.category_id) {
    where.category_id = Number(params.category_id);
  }

  if (params.keyword) {
    where[Op.or] = [
      { name: { [Op.like]: `%${params.keyword}%` } },
      { model: { [Op.like]: `%${params.keyword}%` } },
      { description: { [Op.like]: `%${params.keyword}%` } }
    ];
  }

  const include = [
    { model: Brand, as: 'brand', attributes: ['id', 'name'] },
    { model: Category, as: 'category', attributes: ['id', 'name', 'parent_id'] }
  ];

  const hasStock = isTruthyFlag(params.has_stock);
  const skuWhere = { status: 1 };

  if (params.min_price !== undefined && params.min_price !== '') {
    skuWhere.price = { ...(skuWhere.price || {}), [Op.gte]: Number(params.min_price) };
  }

  if (params.max_price !== undefined && params.max_price !== '') {
    skuWhere.price = { ...(skuWhere.price || {}), [Op.lte]: Number(params.max_price) };
  }

  if (hasStock) {
    skuWhere.stock = { [Op.gt]: 0 };
  }

  const needSkuFilter = hasStock || Object.keys(skuWhere).length > 1;
  if (needSkuFilter) {
    include.push({
      model: Sku,
      as: 'skus',
      attributes: [],
      required: true,
      where: skuWhere
    });
  }

  const result = await Product.findAndCountAll({
    where,
    include,
    distinct: true,
    subQuery: false,
    order: [['id', 'DESC']],
    limit: size,
    offset
  });

  const productIds = result.rows.map((item) => item.id);
  if (productIds.length === 0) {
    return {
      list: [],
      pagination: {
        page: current,
        page_size: size,
        total: 0,
        total_pages: 0
      }
    };
  }

  const [skus, images] = await Promise.all([
    Sku.findAll({
      where: {
        product_id: productIds,
        status: 1,
        ...(hasStock ? { stock: { [Op.gt]: 0 } } : {})
      },
      attributes: ['id', 'product_id', 'sku_code', 'spec', 'price', 'stock', 'status'],
      order: [['price', 'ASC'], ['id', 'ASC']]
    }),
    ProductImage.findAll({
      where: { product_id: productIds },
      attributes: ['id', 'product_id', 'url', 'sort_no'],
      order: [['sort_no', 'ASC'], ['id', 'ASC']]
    })
  ]);

  const skuMap = {};
  for (const item of skus) {
    const productId = item.product_id;
    skuMap[productId] = skuMap[productId] || [];
    skuMap[productId].push(item.toJSON());
  }

  const imageMap = {};
  for (const item of images) {
    const productId = item.product_id;
    imageMap[productId] = imageMap[productId] || [];
    imageMap[productId].push(item.toJSON());
  }

  return {
    list: result.rows.map((row) => {
      const item = row.toJSON();
      item.skus = skuMap[item.id] || [];
      item.images = imageMap[item.id] || [];
      return item;
    }),
    pagination: {
      page: current,
      page_size: size,
      total: result.count,
      total_pages: Math.ceil(result.count / size)
    }
  };
}

async function listCategories({ merchant_id }) {
  const merchantId = Number(merchant_id);
  if (!merchantId) {
    throw new ApiError(400, 'merchant_id 必填');
  }

  const [categories, counts] = await Promise.all([
    Category.findAll({
      where: { merchant_id: merchantId },
      attributes: ['id', 'merchant_id', 'name', 'parent_id', 'created_at'],
      order: [['parent_id', 'ASC'], ['id', 'ASC']]
    }),
    Product.findAll({
      where: { merchant_id: merchantId, status: 1 },
      attributes: ['category_id', [fn('COUNT', col('id')), 'product_count']],
      group: ['category_id'],
      raw: true
    })
  ]);

  const countMap = new Map(counts.map((item) => [Number(item.category_id), Number(item.product_count || 0)]));

  return categories.map((category) => {
    const data = category.toJSON();
    data.product_count = countMap.get(Number(data.id)) || 0;
    return data;
  });
}

async function getProductDetail({ merchant_id, product_id }) {
  const merchantId = Number(merchant_id);
  const productId = Number(product_id);

  if (!merchantId || !productId) {
    throw new ApiError(400, 'merchant_id 和 product_id 必填');
  }

  const product = await Product.findOne({
    where: {
      id: productId,
      merchant_id: merchantId,
      status: 1
    },
    include: [
      { model: Brand, as: 'brand', attributes: ['id', 'name'] },
      { model: Category, as: 'category', attributes: ['id', 'name', 'parent_id'] },
      {
        model: Sku,
        as: 'skus',
        attributes: ['id', 'sku_code', 'spec', 'price', 'stock', 'status'],
        where: { status: 1 },
        required: false,
        separate: true,
        order: [['price', 'ASC'], ['id', 'ASC']]
      },
      {
        model: ProductImage,
        as: 'images',
        attributes: ['id', 'url', 'sort_no'],
        required: false,
        separate: true,
        order: [['sort_no', 'ASC'], ['id', 'ASC']]
      }
    ]
  });

  if (!product) {
    throw new ApiError(404, '产品不存在');
  }

  return product;
}

async function createProduct({ merchant_id, brand_id, category_id, name, model, description, status = 1, skus = [], images = [] }) {
  const merchantId = Number(merchant_id);
  if (!merchantId) throw new ApiError(400, 'merchant_id 必填');
  if (!brand_id || !category_id || !name) throw new ApiError(400, 'brand_id、category_id、name 必填');

  const transaction = await sequelize.transaction();
  try {
    const product = await Product.create(
      {
        merchant_id: merchantId,
        brand_id: Number(brand_id),
        category_id: Number(category_id),
        name: String(name).trim(),
        model: model ? String(model).trim() : null,
        description: description ? String(description) : null,
        status: Number(status) ? 1 : 0
      },
      { transaction }
    );

    // SKUs
    for (const sku of Array.isArray(skus) ? skus : []) {
      if (!sku || !sku.sku_code) continue;
      await Sku.create(
        {
          product_id: product.id,
          sku_code: String(sku.sku_code).trim(),
          spec: sku.spec || null,
          price: sku.price !== undefined && sku.price !== null ? Number(sku.price) : 0,
          stock: sku.stock !== undefined && sku.stock !== null ? Number(sku.stock) : 0,
          status: sku.status === 0 ? 0 : 1
        },
        { transaction }
      );
    }

    // Images
    for (const img of Array.isArray(images) ? images : []) {
      if (!img || !img.url) continue;
      await ProductImage.create(
        {
          product_id: product.id,
          url: String(img.url).trim(),
          sort_no: img.sort_no !== undefined && img.sort_no !== null ? Number(img.sort_no) : 0
        },
        { transaction }
      );
    }

    await transaction.commit();
    await invalidateMerchantProductCache(merchantId);
    return getProductDetail({ merchant_id: merchantId, product_id: product.id });
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function updateProduct({ merchant_id, product_id, brand_id, category_id, name, model, description, status, skus, images }) {
  const merchantId = Number(merchant_id);
  const productId = Number(product_id);
  if (!merchantId || !productId) throw new ApiError(400, 'merchant_id 和 product_id 必填');

  const product = await Product.findOne({ where: { id: productId, merchant_id: merchantId } });
  if (!product) throw new ApiError(404, '产品不存在');

  const transaction = await sequelize.transaction();
  try {
    await product.update(
      {
        brand_id: brand_id ? Number(brand_id) : product.brand_id,
        category_id: category_id ? Number(category_id) : product.category_id,
        name: name !== undefined ? String(name).trim() : product.name,
        model: model !== undefined ? (model ? String(model).trim() : null) : product.model,
        description: description !== undefined ? (description ? String(description) : null) : product.description,
        status: status !== undefined ? (Number(status) ? 1 : 0) : product.status
      },
      { transaction }
    );

    if (Array.isArray(skus)) {
      // 简化策略：先软删除旧 SKU，再插入新 SKU
      await Sku.update({ status: 0 }, { where: { product_id: productId }, transaction });
      for (const sku of skus) {
        if (!sku || !sku.sku_code) continue;
        await Sku.create(
          {
            product_id: productId,
            sku_code: String(sku.sku_code).trim(),
            spec: sku.spec || null,
            price: sku.price !== undefined && sku.price !== null ? Number(sku.price) : 0,
            stock: sku.stock !== undefined && sku.stock !== null ? Number(sku.stock) : 0,
            status: sku.status === 0 ? 0 : 1
          },
          { transaction }
        );
      }
    }

    if (Array.isArray(images)) {
      await ProductImage.destroy({ where: { product_id: productId }, transaction });
      for (const img of images) {
        if (!img || !img.url) continue;
        await ProductImage.create(
          {
            product_id: productId,
            url: String(img.url).trim(),
            sort_no: img.sort_no !== undefined && img.sort_no !== null ? Number(img.sort_no) : 0
          },
          { transaction }
        );
      }
    }

    await transaction.commit();
    await invalidateMerchantProductCache(merchantId);
    return getProductDetail({ merchant_id: merchantId, product_id: productId });
  } catch (error) {
    await transaction.rollback();
    throw error;
  }
}

async function disableProduct({ merchant_id, product_id }) {
  const merchantId = Number(merchant_id);
  const productId = Number(product_id);
  if (!merchantId || !productId) throw new ApiError(400, 'merchant_id 和 product_id 必填');

  const product = await Product.findOne({ where: { id: productId, merchant_id: merchantId } });
  if (!product) throw new ApiError(404, '产品不存在');

  await product.update({ status: 0 });
  await invalidateMerchantProductCache(merchantId);
  return { ok: true };
}

module.exports = {
  listProducts,
  listCategories,
  getProductDetail,
  createProduct,
  updateProduct,
  disableProduct
};
