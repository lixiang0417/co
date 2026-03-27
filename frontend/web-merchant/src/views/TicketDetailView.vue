<script setup>
import { onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { getTicketDetail } from '../api/web';

const route = useRoute();
const router = useRouter();
const ticketId = ref(Number(route.params.id));
const loading = ref(false);
const errorMessage = ref('');
const detail = ref(null);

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
    const res = await getTicketDetail(ticketId.value);
    detail.value = res.data;
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '加载失败';
    detail.value = null;
  } finally {
    loading.value = false;
  }
}

function goConversation() {
  if (!detail.value?.conversation_id) return;
  router.push(`/conversations/${detail.value.conversation_id}`);
}

onMounted(load);
</script>

<template>
  <div>
    <el-page-header :content="`工单 #${ticketId}`" @back="$router.back()" style="margin-bottom: 12px;" />
    <el-alert v-if="errorMessage" type="error" :title="errorMessage" show-icon style="margin-bottom: 12px;" />

    <el-card shadow="never">
      <el-skeleton :loading="loading" animated>
        <template #default>
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
            <div>
              <div style="font-size:16px; font-weight:800;">工单信息</div>
              <div style="margin-top:6px; color:#666; font-size:12px;">
                会话：#{{ detail?.conversation_id }} ｜ 商家：#{{ detail?.merchant_id }}
              </div>
            </div>
            <el-tag :type="statusTagType(detail?.status)" effect="light">{{ statusLabel(detail?.status) }}</el-tag>
          </div>

          <el-divider />

          <el-descriptions :column="1" border>
            <el-descriptions-item label="触发原因">{{ detail?.reason || '-' }}</el-descriptions-item>
            <el-descriptions-item label="分配给">
              {{ detail?.assignee?.nickname || '未分配' }}（{{ detail?.assignee?.phone || '-' }}）
            </el-descriptions-item>
            <el-descriptions-item label="会话摘要">{{ detail?.conversation?.summary || '-' }}</el-descriptions-item>
          </el-descriptions>

          <div style="margin-top: 12px; display:flex; gap:8px;">
            <el-button type="primary" plain @click="goConversation">进入会话处理</el-button>
            <el-button @click="load">刷新</el-button>
          </div>

          <el-divider />

          <div style="font-weight:700; margin-bottom:6px;">工单附加信息</div>
          <el-input :model-value="JSON.stringify(detail?.payload || {}, null, 2)" type="textarea" :rows="10" readonly />
        </template>
      </el-skeleton>
    </el-card>
  </div>
</template>
