<script setup>
import { onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { listWebConversations } from '../api/web';

const route = useRoute();
const router = useRouter();

const loading = ref(false);
const errorMessage = ref('');
const data = ref({ list: [], pagination: { page: 1, page_size: 12, total: 0, total_pages: 0 } });

const filters = reactive({
  status: route.query.status || '',
  keyword: route.query.keyword || '',
  page: Number(route.query.page || 1),
  page_size: 12
});

function statusLabel(status) {
  return status === 'active' ? '进行中' : status === 'handoff' ? '待人工接手' : status === 'closed' ? '已关闭' : status;
}

function statusTagType(status) {
  if (status === 'handoff') return 'warning';
  if (status === 'active') return 'success';
  if (status === 'closed') return 'info';
  return '';
}

function snippet(text) {
  if (!text) return '暂无消息';
  const s = String(text).replace(/\s+/g, ' ').trim();
  return s.length > 60 ? s.slice(0, 60) + '…' : s;
}

async function load() {
  loading.value = true;
  try {
    errorMessage.value = '';
    const res = await listWebConversations({
      status: filters.status,
      keyword: filters.keyword,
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
  router.push(`/conversations/${id}`);
}

function syncQuery() {
  router.replace({
    path: '/conversations',
    query: {
      ...(filters.status ? { status: filters.status } : {}),
      ...(filters.keyword ? { keyword: filters.keyword } : {}),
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
  filters.keyword = '';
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
    <el-page-header content="会话列表" style="margin-bottom: 12px;" />

    <el-card shadow="never" style="margin-bottom: 12px;">
      <el-form inline>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" style="width: 180px">
            <el-option label="全部" value="" />
            <el-option label="进行中" value="active" />
            <el-option label="待人工接手" value="handoff" />
            <el-option label="已关闭" value="closed" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filters.keyword" placeholder="客户昵称/手机/摘要" style="width: 260px" clearable />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="onSearch">查询</el-button>
          <el-button @click="onReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-alert
        v-if="errorMessage"
        type="error"
        :title="errorMessage"
        show-icon
        style="margin-top: 8px;"
      />
    </el-card>

    <el-row :gutter="12">
      <el-col
        v-for="conv in data.list"
        :key="conv.id"
        :xs="24"
        :sm="12"
        :md="8"
        style="margin-bottom: 12px;"
      >
        <el-card shadow="hover" class="card-click" @click="openDetail(conv.id)">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px;">
            <div>
              <div style="font-weight:800;">会话 #{{ conv.id }}</div>
              <div style="font-size:12px; color:#666; margin-top:4px;">
                客户：{{ conv.customer?.nickname || '未知' }}（{{ conv.customer?.phone || '-' }}）
              </div>
            </div>
            <el-tag :type="statusTagType(conv.status)" effect="light">{{ statusLabel(conv.status) }}</el-tag>
          </div>

          <div style="font-size:13px; margin-top:10px; color:#333; line-height:1.5; min-height:40px;">
            {{ snippet(conv.last_message?.content || conv.summary) }}
          </div>

          <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:10px;">
            <el-tag v-if="conv.latest_ticket" type="warning" effect="plain">工单 #{{ conv.latest_ticket.ticket_id }} · {{ conv.latest_ticket.ticket_status }}</el-tag>
            <el-tag v-if="conv.latest_quote" type="success" effect="plain">报价 #{{ conv.latest_quote.quote_id }} · {{ conv.latest_quote.quote_status }} · ¥{{ Number(conv.latest_quote.total_amount || 0).toFixed(2) }}</el-tag>
          </div>

          <div style="font-size:12px; color:#999; margin-top:10px; display:flex; justify-content:space-between;">
            <span>更新时间：{{ conv.updated_at }}</span>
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
