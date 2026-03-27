<script setup>
import { computed } from 'vue';
import { RouterLink, RouterView, useRouter } from 'vue-router';
import { clearWebSession, getWebSession } from '../utils/auth';

const router = useRouter();
const session = computed(() => getWebSession() || {});

const activeMenu = computed(() => {
  const path = router.currentRoute.value.path || '/';
  if (path.startsWith('/conversations')) return '/conversations';
  if (path.startsWith('/tickets')) return '/tickets';
  if (path.startsWith('/quotes')) return '/quotes';
  return path;
});

function roleLabel(role) {
  switch (role) {
    case 'admin':
      return '管理员';
    case 'staff':
      return '员工';
    default:
      return role || '-';
  }
}

function logout() {
  clearWebSession();
  router.replace('/login');
}
</script>

<template>
  <el-container style="min-height: 100vh;">
    <el-aside width="240px" style="border-right:1px solid #ebeef5; padding:12px;">
      <div style="padding:8px 8px 14px;">
        <div style="font-size:18px;font-weight:800;">商家运营后台</div>
        <div style="font-size:12px;color:#666;margin-top:4px;">智能家居 AI 导购 · 会话处理 · 人工审核报价</div>
      </div>

      <el-menu router :default-active="activeMenu" style="border-right:none;">
        <el-menu-item index="/dashboard">工作台</el-menu-item>
        <el-menu-item index="/products">商品库</el-menu-item>
        <el-menu-item index="/conversations">会话处理</el-menu-item>
        <el-menu-item index="/tickets">工单管理</el-menu-item>
        <el-menu-item index="/quotes">报价管理</el-menu-item>
        <el-menu-item index="/kb">知识库 / 向量索引</el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header style="display:flex;align-items:center;justify-content:space-between; border-bottom:1px solid #ebeef5;">
        <div>
          <div style="font-size:16px;font-weight:700;">欢迎回来，{{ session.nickname || '商家员工' }}</div>
          <div style="font-size:12px;color:#666; margin-top:2px;">
            商家ID：{{ session.merchantId }} ｜ 员工ID：{{ session.staffId }} ｜ 角色：{{ roleLabel(session.role) }}
          </div>
        </div>
        <el-button type="danger" @click="logout">退出登录</el-button>
      </el-header>

      <el-main style="background:#fafafa;">
        <RouterView />
      </el-main>
    </el-container>
  </el-container>
</template>
