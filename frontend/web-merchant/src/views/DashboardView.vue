<script setup>
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { getDashboardStats } from '../api/web';

const router = useRouter();
const loading = ref(false);
const stats = ref({
  conversation_total: 0,
  conversation_handoff: 0,
  ticket_open: 0,
  quote_draft: 0
});

async function load() {
  loading.value = true;
  try {
    const res = await getDashboardStats();
    stats.value = res.data;
  } finally {
    loading.value = false;
  }
}

function go(path) {
  router.push(path);
}

onMounted(load);
</script>

<template>
  <div>
    <el-page-header content="工作台" style="margin-bottom: 12px;" />

    <el-row :gutter="12">
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="card-click" shadow="hover" @click="go('/conversations')">
          <div class="card-title">会话总数</div>
          <div class="card-number">{{ stats.conversation_total }}</div>
          <div class="card-sub">点击进入会话列表</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="card-click" shadow="hover" @click="go('/conversations?status=handoff')">
          <div class="card-title">待人工接手</div>
          <div class="card-number">{{ stats.conversation_handoff }}</div>
          <div class="card-sub">优先处理待接手会话</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="card-click" shadow="hover" @click="go('/tickets?status=open')">
          <div class="card-title">待处理工单</div>
          <div class="card-number">{{ stats.ticket_open }}</div>
          <div class="card-sub">点击进入工单列表</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="card-click" shadow="hover" @click="go('/quotes?status=draft')">
          <div class="card-title">待审核报价</div>
          <div class="card-number">{{ stats.quote_draft }}</div>
          <div class="card-sub">点击进入报价列表</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="12" style="margin-top: 12px;">
      <el-col :xs="24" :md="8">
        <el-card class="card-click" shadow="hover" @click="go('/products')">
          <div class="quick-title">商品库管理</div>
          <div class="quick-desc">维护商品、SKU、价格、库存，给 AI 导购提供准确数据</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="8">
        <el-card class="card-click" shadow="hover" @click="go('/kb')">
          <div class="quick-title">知识库 / 向量索引</div>
          <div class="quick-desc">商品库/FAQ 更新后，可一键重建索引，提高回答命中率</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="8">
        <el-card shadow="hover">
          <div class="quick-title">操作建议</div>
          <div class="quick-desc">建议流程：先处理待接手会话 → 转工单 → 审核报价草稿 → 发送给客户</div>
          <el-divider />
          <el-button size="small" type="primary" :loading="loading" @click="load">刷新数据</el-button>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.card-click { cursor: pointer; }
.card-title { font-size: 13px; color: #666; }
.card-number { font-size: 28px; font-weight: 800; margin-top: 6px; }
.card-sub { font-size: 12px; color: #999; margin-top: 6px; }
.quick-title { font-size: 16px; font-weight: 700; }
.quick-desc { font-size: 12px; color: #666; margin-top: 6px; line-height: 1.5; }
</style>
