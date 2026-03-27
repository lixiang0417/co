<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { setWebSession } from '../utils/auth';
import { webLogin } from '../api/web';

const router = useRouter();
const loading = ref(false);
const errorMessage = ref('');

const form = reactive({
  merchantId: 1,
  staffId: 2,
  nickname: '设计-小李',
  role: 'staff',
});

const presets = [
  { merchantId: 1, staffId: 1, nickname: '销售-小张', role: 'staff' },
  { merchantId: 1, staffId: 2, nickname: '设计-小李', role: 'staff' },
];

function usePreset(item) {
  Object.assign(form, item);
}

function roleLabel(role) {
  return role === 'admin' ? '管理员' : '员工';
}

async function submit() {
  try {
    loading.value = true;
    errorMessage.value = '';

    const response = await webLogin({
      user_id: Number(form.staffId),
    });

    const payload = response.data;
    const user = payload.user || {};

    setWebSession({
      token: payload.token,
      merchantId: Number(user.merchant_id || form.merchantId),
      staffId: Number(user.id || form.staffId),
      nickname: user.nickname || form.nickname,
      role: user.role || form.role,
      merchantName: user.merchant?.name || '',
    });

    router.replace('/products');
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="login-shell">
    <div class="login-card">
      <section class="login-hero">
        <h1>智能家居 AI 导购商家后台</h1>
        <p>
          中文后台界面已对接你的 Express + Sequelize 后端，覆盖商品库、会话处理、转人工工单和报价审核流程。
        </p>
        <div class="tip-box" style="background: rgba(255, 255, 255, .12); color: #fff; border-color: rgba(255, 255, 255, .15);">
          <div><strong>接口前缀：</strong>/api/auth/*、/api/web/*</div>
          <div class="small" style="margin-top: 8px;">
            当前使用后端已有的 JWT 登录接口，演示时可直接用员工 user_id 登录。
          </div>
        </div>
        <div class="preset-list">
          <button class="btn btn-secondary" type="button" @click="usePreset(presets[0])">商家 1 · 销售小张</button>
          <button class="btn btn-secondary" type="button" @click="usePreset(presets[1])">商家 1 · 设计小李</button>
        </div>
      </section>

      <section class="login-form">
        <h2 class="page-title">进入商家后台</h2>
        <p class="page-desc">默认直接调用 <code>/api/auth/web-login</code> 获取登录令牌。</p>

        <div class="form-row">
          <div class="form-item">
            <label>商家 ID（展示用）</label>
            <input v-model.number="form.merchantId" class="input" type="number" min="1" />
          </div>
          <div class="form-item">
            <label>员工 user_id</label>
            <input v-model.number="form.staffId" class="input" type="number" min="1" />
          </div>
        </div>

        <div class="form-row">
          <div class="form-item">
            <label>员工昵称（展示用）</label>
            <input v-model="form.nickname" class="input" placeholder="例如：设计-小李" />
          </div>
          <div class="form-item">
            <label>角色（展示用）</label>
            <select v-model="form.role" class="select">
              <option value="staff">员工</option>
              <option value="admin">管理员</option>
            </select>
          </div>
        </div>

        <div class="tip-box">
          <strong>建议演示账号：</strong><br />
          销售：user_id=1<br />
          设计师：user_id=2<br />
          当前显示角色：{{ roleLabel(form.role) }}
        </div>

        <div v-if="errorMessage" class="tip-box" style="margin-bottom: 16px; border-color: #fecaca; background: #fef2f2; color: #991b1b;">
          {{ errorMessage }}
        </div>

        <button class="btn btn-primary" type="button" :disabled="loading" @click="submit">
          {{ loading ? '登录中...' : '进入系统' }}
        </button>
      </section>
    </div>
  </div>
</template>
