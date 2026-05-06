const fs = require('fs');
const path = require('path');
const http = require('http');
const https = require('https');
require('../src/models');
const { connectDatabase, sequelize } = require('../src/config/database');
const { Product, Brand, Category, ProductImage } = require('../src/models');

const projectRoot = path.resolve(__dirname, '..', '..');
const assetDir = path.join(
  projectRoot,
  'frontend',
  'wechat-miniprogram',
  'assets',
  'product-real-images'
);
const forceRefresh = process.argv.includes('--force');

function cleanSearchName(product) {
  const brand = product.brand?.name || '';
  const category = product.category?.name || '';
  const name = product.name || '';
  const model = product.model || '';

  if (/测试款\d+/i.test(name)) {
    return `${brand} ${category} 智能家居 产品图`;
  }

  if (/室内摄像机\s*Mini\s*\d+/i.test(name)) {
    return `${brand} 室内摄像机 Mini 产品图`;
  }

  if (/人体传感器\s*T\d+/i.test(name)) {
    return `${brand} 人体传感器 产品图`;
  }

  if (/门窗传感器\s*T\d+/i.test(name)) {
    return `${brand} 门窗传感器 产品图`;
  }

  if (/温湿度传感器\s*T\d+/i.test(name)) {
    return `${brand} 温湿度传感器 产品图`;
  }

  if (/智能插座\s*\d+代/i.test(name)) {
    return `${brand} 智能插座 产品图`;
  }

  if (/场景面板\s*\d+键/i.test(name)) {
    return `${brand} 场景面板 产品图`;
  }

  return `${name} ${model} 产品图`;
}

function bingImageUrl(query) {
  const encoded = encodeURIComponent(query);
  return `https://tse1.mm.bing.net/th?q=${encoded}&w=800&h=800&c=7&rs=1&p=0&o=5&pid=1.7`;
}

function safeFilePart(value) {
  return String(value || '')
    .trim()
    .replace(/[<>:"/\\|?*\u0000-\u001F]/g, '')
    .replace(/\s+/g, '_')
    .replace(/_+/g, '_')
    .slice(0, 90);
}

function buildProductImageFilename(product) {
  const id = String(product.id).padStart(3, '0');
  const name = safeFilePart(product.name || `product_${product.id}`);
  return `${id}_${name}.jpg`;
}

function requestBuffer(url, redirectCount = 0) {
  return new Promise((resolve, reject) => {
    const client = url.startsWith('https:') ? https : http;
    const request = client.get(
      url,
      {
        headers: {
          'User-Agent': 'Mozilla/5.0 SmartHomeAiImageSeeder/1.0',
          Accept: 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8'
        },
        timeout: 20000
      },
      (response) => {
        const statusCode = response.statusCode || 0;
        if ([301, 302, 303, 307, 308].includes(statusCode) && response.headers.location) {
          response.resume();
          if (redirectCount >= 5) {
            reject(new Error(`too many redirects for ${url}`));
            return;
          }
          const nextUrl = new URL(response.headers.location, url).toString();
          requestBuffer(nextUrl, redirectCount + 1).then(resolve).catch(reject);
          return;
        }

        if (statusCode < 200 || statusCode >= 300) {
          response.resume();
          reject(new Error(`image request failed: HTTP ${statusCode}`));
          return;
        }

        const chunks = [];
        response.on('data', (chunk) => chunks.push(chunk));
        response.on('end', () => resolve(Buffer.concat(chunks)));
      }
    );

    request.on('timeout', () => {
      request.destroy(new Error(`image request timeout: ${url}`));
    });
    request.on('error', reject);
  });
}

async function downloadProductImage(product) {
  const query = cleanSearchName(product);
  const fileName = buildProductImageFilename(product);
  const absolutePath = path.join(assetDir, fileName);
  const assetUrl = `/assets/product-real-images/${fileName}`;

  if (!forceRefresh && fs.existsSync(absolutePath)) {
    return {
      query,
      assetUrl,
      skipped: true
    };
  }

  const url = bingImageUrl(query);
  const buffer = await requestBuffer(url);
  if (buffer.length < 1024) {
    throw new Error(`downloaded image is too small for product ${product.id}`);
  }

  fs.writeFileSync(absolutePath, buffer);
  return {
    query,
    assetUrl,
    skipped: false
  };
}

async function upsertProductImage(productId, assetUrl, transaction) {
  const existing = await ProductImage.findOne({
    where: { product_id: productId },
    order: [['sort_no', 'ASC'], ['id', 'ASC']],
    transaction
  });

  if (existing) {
    await existing.update({ url: assetUrl, sort_no: 1 }, { transaction });
    return;
  }

  await ProductImage.create(
    {
      product_id: productId,
      url: assetUrl,
      sort_no: 1
    },
    { transaction }
  );
}

async function main() {
  fs.mkdirSync(assetDir, { recursive: true });
  await connectDatabase();

  const products = await Product.findAll({
    include: [
      { model: Brand, as: 'brand', attributes: ['name'] },
      { model: Category, as: 'category', attributes: ['name'] }
    ],
    order: [['id', 'ASC']]
  });

  const results = [];
  const failures = [];

  for (const productModel of products) {
    const product = productModel.toJSON();
    try {
      const { query, assetUrl, skipped } = await downloadProductImage(product);
      const transaction = await sequelize.transaction();
      try {
        await upsertProductImage(product.id, assetUrl, transaction);
        await transaction.commit();
      } catch (error) {
        await transaction.rollback();
        throw error;
      }

      results.push({
        id: product.id,
        name: product.name,
        query,
        assetUrl
      });
      console.log(`[${skipped ? 'skip' : 'ok'}] #${product.id} ${product.name} -> ${assetUrl}`);
    } catch (error) {
      failures.push({
        id: product.id,
        name: product.name,
        error: error.message
      });
      console.error(`[fail] #${product.id} ${product.name}: ${error.message}`);
    }
  }

  const manifestPath = path.join(assetDir, 'manifest.json');
  fs.writeFileSync(
    manifestPath,
    JSON.stringify({ generated_at: new Date().toISOString(), results, failures }, null, 2),
    'utf8'
  );

  await sequelize.close();

  if (failures.length) {
    console.error(`Completed with ${failures.length} failures. See ${manifestPath}`);
    process.exitCode = 1;
    return;
  }

  console.log(`Completed: ${results.length} product images refreshed.`);
}

main().catch(async (error) => {
  console.error(error);
  try {
    await sequelize.close();
  } catch (_) {
    // ignore close errors in CLI script
  }
  process.exit(1);
});
