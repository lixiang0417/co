<script setup>
import { onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { listWebQuotes } from '../api/web';

const route = useRoute();
const router = useRouter();

const loading = ref(false);
const errorMessage = ref('');
const data = ref({ list: [], pagination: { page: 1, page_size: 12, total: 0, total_pages: 0 } });

const filters = reactive({
  status: route.query.status || '',
  page: Number(route.query.page || 1),
  page_size: 12
});

function statusLabel(status) {
  return status === 'draft' ? '草稿' : status === 'sent' ? '已发送' : status === 'accepted' ? '已接受' : status === 'rejected' ? '已拒绝' : status;
}

function statusTagType(status) {
  if (status === 'draft') return 'warning';
  if (status === 'sent') return 'primary';
  if (status === 'accepted') return 'success';
  if (status === 'rejected') return 'danger';
  return '';
}

async function load() {
  loading.value = true;
  try {
    errorMessage.value = '';
    const res = await listWebQuotes({
      status: filters.status,
      page: filters.page,
      page_size: filters.page_size
    });
    data.value = res.data;
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '加载失败';
  } finally {
    loading.value = false;
  }
}

function openEdit(q) {
  // 仍复用原来的 /quotes 页（编辑器）
  router.push({
    path: '/quotes/editor',
    query: {
      quote_id: q.id,
      conversation_id: q.conversation_id || '',
      user_id: q.user_id || ''
    }
  });
}

function syncQuery() {
  router.replace({
    path: '/quotes',
    query: {
      ...(filters.status ? { status: filters.status } : {}),
      page: String(filters.page)
    }
  });
}

function onSearch() {
  filters.page = 1;
  syncQuery();
  load();
}

function onReset() {
  filters.status = '';
  filters.page = 1;
  syncQuery();
  load();
}

function onPageChange(page) {
  filters.page = page;
  syncQuery();
  load();
}

watch(
  () => route.query.status,
  (v) => {
    filters.status = v || '';
  }
);

onMounted(load);
</script>

<template>
  <div>
    <el-page-header content="报价列表" style="margin-bottom: 12px;" />

    <el-card shadow="never" style="margin-bottom: 12px;">
      <el-form inline>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" style="width: 180px">
            <el-option label="全部" value="" />
            <el-option label="草稿" value="draft" />
            <el-option label="已发送" value="sent" />
            <el-option label="已接受" value="accepted" />
            <el-option label="已拒绝" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="onSearch">查询</el-button>
          <el-button @click="onReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-alert v-if="errorMessage" type="error" :title="errorMessage" show-icon style="margin-top: 8px;" />
    </el-card>

    <el-row :gutter="12">
      <el-col
        v-for="q in data.list"
        :key="q.id"
        :xs="24"
        :sm="12"
        :md="8"
        style="margin-bottom: 12px;"
      >
        <el-card shadow="hover" class="card-click" @click="openEdit(q)">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px;">
            <div>
              <div style="font-weight:800;">报价 #{{ q.id }}</div>
              <div style="font-size:12px; color:#666; margin-top:4px;">客户：{{ q.customer?.nickname || '-' }}（{{ q.customer?.phone || '-' }}）</div>
            </div>
            <el-tag :type="statusTagType(q.status)" effect="light">{{ statusLabel(q.status) }}</el-tag>
          </div>

          <div style="margin-top: 10px; font-size: 22px; font-weight: 900;">¥{{ Number(q.total_amount || 0).toFixed(2) }}</div>

          <div style="margin-top: 10px; font-size: 12px; color:#666;">
            会话：#{{ q.conversation_id || '-' }} ｜ 工单：#{{ q.ticket_id || '-' }}
          </div>

          <div style="font-size:12px; color:#999; margin-top:10px; display:flex; justify-content:space-between;">
            <span>更新时间：{{ q.updated_at }}</span>
            <span>点击进入审核</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never">
      <div style="display:flex; justify-content:flex-end;">
        <el-pagination
          background
          layout="prev, pager, next"
          :page-size="data.pagination.page_size"
          :current-page="data.pagination.page"
          :total="data.pagination.total"
          @current-change="onPageChange"
        />
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.card-click { cursor: pointer; }
</style>
