<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { listWebProducts, createWebProduct, deleteWebProduct } from '../api/web';
import { getWebSession } from '../utils/auth';

const session = getWebSession();
const loading = ref(false);
const errorMessage = ref('');
const products = ref([]);
const dialogVisible = ref(false);
const saving = ref(false);
const form = reactive({
  name: '',
  model: '',
  brand_id: '',
  category_id: '',
  description: '',
  status: 1,
  sku_code: '',
  price: 0,
  stock: 0,
  image_url: ''
});
const pagination = ref({
  page: 1,
  page_size: 10,
  total: 0,
  total_pages: 0,
});

const filters = reactive({
  merchant_id: session?.merchantId || 1,
  keyword: '',
  brand_id: '',
  category_id: '',
  status: '',
  has_stock: '',
  page: 1,
  page_size: 10,
});

const totalSkuCount = computed(() =>
  products.value.reduce((sum, item) => sum + (item.skus?.length || 0), 0)
);

const onlineCount = computed(() =>
  products.value.filter((item) => Number(item.status) === 1).length
);

function formatSpec(spec) {
  if (!spec) return '-';
  return Object.entries(spec)
    .map(([key, value]) => `${key}: ${value}`)
    .join(' / ');
}

function handleImageError(event) {
  event.target.src = '/placeholder-product.png';
}

async function loadProducts() {
  try {
    loading.value = true;
    errorMessage.value = '';
    const response = await listWebProducts(filters);
    products.value = response.data.list || [];
    pagination.value = response.data.pagination || pagination.value;
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  Object.assign(form, {
    name: '',
    model: '',
    brand_id: '',
    category_id: '',
    description: '',
    status: 1,
    sku_code: '',
    price: 0,
    stock: 0,
    image_url: ''
  });
  dialogVisible.value = true;
}

async function submitCreate() {
  saving.value = true;
  try {
    await createWebProduct({
      brand_id: Number(form.brand_id),
      category_id: Number(form.category_id),
      name: form.name,
      model: form.model,
      description: form.description,
      status: Number(form.status),
      skus: form.sku_code
        ? [{ sku_code: form.sku_code, price: Number(form.price), stock: Number(form.stock) }]
        : [],
      images: form.image_url ? [{ url: form.image_url, sort_no: 1 }] : []
    });
    dialogVisible.value = false;
    await loadProducts();
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '创建失败';
  } finally {
    saving.value = false;
  }
}

async function removeProduct(productId) {
  try {
    await deleteWebProduct(productId);
    await loadProducts();
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '下架失败';
  }
}

function resetFilters() {
  filters.keyword = '';
  filters.brand_id = '';
  filters.category_id = '';
  filters.status = '';
  filters.has_stock = '';
  filters.page = 1;
  loadProducts();
}

function changePage(delta) {
  const nextPage = Number(pagination.value.page) + delta;
  if (nextPage < 1 || nextPage > Number(pagination.value.total_pages || 1)) return;
  filters.page = nextPage;
  loadProducts();
}

onMounted(loadProducts);
</script>

<template>
  <div class="page">
    <h2 class="page-title">产品查询</h2>
    <p class="page-desc">商家后台用于查看当前商家产品、SKU、价格和库存，也支持按关键词筛选。</p>

    <div class="stat-grid" style="margin-bottom: 20px;">
      <div class="stat-card">
        <div class="stat-label">当前页产品数</div>
        <div class="stat-value">{{ products.length }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">当前页 SKU 数</div>
        <div class="stat-value">{{ totalSkuCount }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">上架产品数</div>
        <div class="stat-value">{{ onlineCount }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">总记录数</div>
        <div class="stat-value">{{ pagination.total }}</div>
      </div>
    </div>

    <div class="card">
      <div class="form-row">
        <div class="form-item">
          <label>商家 ID</label>
          <input v-model.number="filters.merchant_id" class="input" type="number" min="1" />
        </div>
        <div class="form-item">
          <label>关键词</label>
          <input v-model="filters.keyword" class="input" placeholder="按产品名 / 型号 / 描述搜索" />
        </div>
        <div class="form-item">
          <label>品牌 ID</label>
          <input v-model="filters.brand_id" class="input" placeholder="可选" />
        </div>
        <div class="form-item">
          <label>品类 ID</label>
          <input v-model="filters.category_id" class="input" placeholder="可选" />
        </div>
      </div>

      <div class="form-row">
        <div class="form-item">
          <label>产品状态</label>
          <select v-model="filters.status" class="select">
            <option value="">全部</option>
            <option value="1">上架</option>
            <option value="0">下架</option>
          </select>
        </div>
        <div class="form-item">
          <label>库存过滤</label>
          <select v-model="filters.has_stock" class="select">
            <option value="">全部</option>
            <option value="1">仅看有库存</option>
          </select>
        </div>
        <div class="form-item">
          <label>每页数量</label>
          <input v-model.number="filters.page_size" class="input" type="number" min="1" max="100" />
        </div>
      </div>

      <div class="toolbar">
        <el-button type="primary" @click="loadProducts">查询产品</el-button>
        <el-button @click="resetFilters">重置</el-button>
        <el-button type="success" plain @click="openCreate">新增产品</el-button>
        <span class="muted">（提示：新增时需要填写 brand_id、category_id）</span>
      </div>

      <div v-if="errorMessage" class="tip-box" style="margin-top: 16px; border-color: #fecaca; background: #fef2f2; color: #991b1b;">
        {{ errorMessage }}
      </div>
    </div>

    <div class="card">
      <div v-if="loading" class="empty">加载中...</div>

      <div v-else-if="!products.length" class="empty">
        暂无产品数据，请确认 merchant_id 是否正确，或后端是否已导入模拟数据。
      </div>

      <div v-else class="product-card-list">
        <article v-for="product in products" :key="product.id" class="product-card">
          <img
            class="image-thumb"
            :src="product.images?.[0]?.url || '/placeholder-product.png'"
            :alt="product.name"
            @error="handleImageError"
          />

          <div>
            <h3 class="product-title">{{ product.name }}</h3>
            <div class="product-meta" style="display:flex; flex-wrap:wrap; gap:6px; align-items:center;">
              <span class="badge">ID {{ product.id }}</span>
              <span class="badge gray">型号 {{ product.model || '-' }}</span>
              <span class="badge success">品牌 {{ product.brand?.name || '-' }}</span>
              <span class="badge warning">品类 {{ product.category?.name || '-' }}</span>
              <span class="badge" :class="Number(product.status) === 1 ? 'success' : 'gray'">
                {{ Number(product.status) === 1 ? '上架' : '下架' }}
              </span>
              <el-button size="small" type="danger" plain @click="removeProduct(product.id)">下架</el-button>
            </div>
            <p class="muted" style="margin: 0 0 12px;">{{ product.description || '暂无描述' }}</p>

            <div class="sku-chip-list">
              <div v-for="sku in product.skus || []" :key="sku.id" class="sku-chip">
                <div><strong>{{ sku.sku_code }}</strong></div>
                <div>¥{{ Number(sku.price).toFixed(2) }} / 库存 {{ sku.stock }}</div>
                <div class="muted">{{ formatSpec(sku.spec) }}</div>
              </div>
            </div>
          </div>
        </article>
      </div>

      <div class="pagination">
        <button class="btn btn-ghost" type="button" @click="changePage(-1)">上一页</button>
        <span class="muted">
          第 {{ pagination.page }} / {{ pagination.total_pages || 1 }} 页，共 {{ pagination.total }} 条
        </span>
        <button class="btn btn-ghost" type="button" @click="changePage(1)">下一页</button>
      </div>
    </div>
  </div>

  <el-dialog v-model="dialogVisible" title="新增产品" width="560px">
    <el-form label-width="90px">
      <el-form-item label="产品名称">
        <el-input v-model="form.name" placeholder="必填" />
      </el-form-item>
      <el-form-item label="型号">
        <el-input v-model="form.model" placeholder="可选" />
      </el-form-item>
      <el-form-item label="品牌ID">
        <el-input v-model="form.brand_id" placeholder="必填，例如 1" />
      </el-form-item>
      <el-form-item label="品类ID">
        <el-input v-model="form.category_id" placeholder="必填，例如 1" />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="3" />
      </el-form-item>
      <el-divider />
      <el-form-item label="SKU编码">
        <el-input v-model="form.sku_code" placeholder="可选" />
      </el-form-item>
      <el-form-item label="价格">
        <el-input-number v-model="form.price" :min="0" />
      </el-form-item>
      <el-form-item label="库存">
        <el-input-number v-model="form.stock" :min="0" />
      </el-form-item>
      <el-form-item label="图片URL">
        <el-input v-model="form.image_url" placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="dialogVisible=false">取消</el-button>
      <el-button type="primary" :loading="saving" @click="submitCreate">保存</el-button>
    </template>
  </el-dialog>
</template>
