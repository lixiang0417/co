<script setup>
import { onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { listWebTickets } from '../api/web';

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
  return status === 'open' ? '待处理' : status === 'in_progress' ? '处理中' : status === 'resolved' ? '已解决' : status === 'closed' ? '已关闭' : status;
}

function statusTagType(status) {
  if (status === 'open') return 'warning';
  if (status === 'in_progress') return 'primary';
  if (status === 'resolved') return 'success';
  if (status === 'closed') return 'info';
  return '';
}

async function load() {
  loading.value = true;
  try {
    errorMessage.value = '';
    const res = await listWebTickets({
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

function openDetail(id) {
  router.push(`/tickets/${id}`);
}

function syncQuery() {
  router.replace({
    path: '/tickets',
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
    <el-page-header content="工单列表" style="margin-bottom: 12px;" />

    <el-card shadow="never" style="margin-bottom: 12px;">
      <el-form inline>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" style="width: 180px">
            <el-option label="全部" value="" />
            <el-option label="待处理" value="open" />
            <el-option label="处理中" value="in_progress" />
            <el-option label="已解决" value="resolved" />
            <el-option label="已关闭" value="closed" />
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
        v-for="t in data.list"
        :key="t.id"
        :xs="24"
        :sm="12"
        :md="8"
        style="margin-bottom: 12px;"
      >
        <el-card shadow="hover" class="card-click" @click="openDetail(t.id)">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px;">
            <div>
              <div style="font-weight:800;">工单 #{{ t.id }}</div>
              <div style="font-size:12px; color:#666; margin-top:4px;">会话：#{{ t.conversation_id }}</div>
            </div>
            <el-tag :type="statusTagType(t.status)" effect="light">{{ statusLabel(t.status) }}</el-tag>
          </div>

          <div style="font-size:13px; margin-top:10px; color:#333; line-height:1.5; min-height:40px;">
            {{ t.reason || '暂无触发原因' }}
          </div>

          <div style="font-size:12px; color:#666; margin-top:10px;">
            分配给：{{ t.assignee?.nickname || '未分配' }}（{{ t.assignee?.phone || '-' }}）
          </div>

          <div style="font-size:12px; color:#999; margin-top:10px; display:flex; justify-content:space-between;">
            <span>更新时间：{{ t.updated_at }}</span>
            <span>点击进入处理</span>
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
