<script setup>
import { onMounted, reactive, ref } from 'vue';
import { useRoute } from 'vue-router';
import {
  generateQuote,
  getAiQuoteSuggestion,
  getLatestConversationQuote,
  getQuoteDetail,
  updateQuote,
} from '../api/web';
import { getWebSession } from '../utils/auth';

const route = useRoute();
const session = getWebSession();

const form = reactive({
  merchant_id: session?.merchantId || 1,
  user_id: 3,
  conversation_id: 1,
  ticket_id: '',
  status: 'draft',
  remark: 'AI 已生成初步报价清单，待人工审核后再发送给客户。',
  items: [],
});

const aiForm = reactive({
  budget: 5000,
  top_k: 6,
});

const queryForm = reactive({
  quoteId: '',
});

const saving = ref(false);
const loading = ref(false);
const aiLoading = ref(false);
const errorMessage = ref('');
const quoteDetail = ref(null);
const aiPlan = ref(null);

function quoteStatusLabel(status) {
  switch (status) {
    case 'draft':
      return '草稿';
    case 'sent':
      return '已发送';
    case 'accepted':
      return '已接受';
    case 'rejected':
      return '已拒绝';
    default:
      return status || '-';
  }
}

function addItem() {
  form.items.push({ sku_id: '', quantity: 1, unit_price: '' });
}

function removeItem(index) {
  form.items.splice(index, 1);
}

function normalizeOptionalNumber(value) {
  return value === '' || value === null || value === undefined ? null : Number(value);
}

function setFormFromQuote(quote) {
  if (!quote) return;
  quoteDetail.value = quote;
  queryForm.quoteId = quote.id;
  form.user_id = Number(quote.user_id);
  form.conversation_id = quote.conversation_id || '';
  form.ticket_id = quote.ticket_id || '';
  form.status = quote.status;
  form.remark = quote.remark || '';
  form.items = (quote.items || []).map((item) => ({
    sku_id: Number(item.sku_id || item.sku?.id),
    quantity: Number(item.quantity || 1),
    unit_price: Number(item.unit_price || item.sku?.price || 0),
  }));
}

async function loadDetail() {
  if (!queryForm.quoteId) {
    errorMessage.value = '请先输入报价单 ID';
    return;
  }
  try {
    loading.value = true;
    errorMessage.value = '';
    const response = await getQuoteDetail(queryForm.quoteId);
    setFormFromQuote(response.data);
  } catch (error) {
    errorMessage.value = error.message;
    quoteDetail.value = null;
  } finally {
    loading.value = false;
  }
}

async function loadLatestDraftByConversation() {
  if (!form.conversation_id) {
    errorMessage.value = '请先输入会话 ID';
    return;
  }

  try {
    loading.value = true;
    errorMessage.value = '';
    const response = await getLatestConversationQuote(form.conversation_id);
    if (!response.data) {
      quoteDetail.value = null;
      queryForm.quoteId = '';
      form.items = [];
      errorMessage.value = '当前会话暂无报价草稿，可先点击“AI 推荐报价”生成。';
      return;
    }
    setFormFromQuote(response.data);
  } catch (error) {
    errorMessage.value = error.message;
    quoteDetail.value = null;
  } finally {
    loading.value = false;
  }
}

async function saveQuote(statusOverride = null) {
  try {
    saving.value = true;
    errorMessage.value = '';

    const payload = {
      user_id: Number(form.user_id),
      conversation_id: normalizeOptionalNumber(form.conversation_id),
      ticket_id: normalizeOptionalNumber(form.ticket_id),
      status: statusOverride || form.status,
      remark: form.remark || null,
      items: form.items.map((item) => ({
        sku_id: Number(item.sku_id),
        quantity: Number(item.quantity || 1),
        unit_price: item.unit_price === '' || item.unit_price === null || item.unit_price === undefined ? null : Number(item.unit_price),
      })),
    };

    const response = queryForm.quoteId
      ? await updateQuote(queryForm.quoteId, payload)
      : await generateQuote(payload);

    setFormFromQuote(response.data);
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    saving.value = false;
  }
}

async function fillByAiSuggestion() {
  try {
    aiLoading.value = true;
    errorMessage.value = '';

    const response = await getAiQuoteSuggestion({
      merchant_id: Number(form.merchant_id),
      user_id: Number(form.user_id),
      conversation_id: normalizeOptionalNumber(form.conversation_id),
      ticket_id: normalizeOptionalNumber(form.ticket_id),
      budget: aiForm.budget === '' || aiForm.budget === null ? null : Number(aiForm.budget),
      top_k: Number(aiForm.top_k || 6),
    });

    aiPlan.value = response.data;
    if (Array.isArray(response.data.items) && response.data.items.length) {
      form.items = response.data.items.map((item) => ({
        sku_id: Number(item.sku_id),
        quantity: Number(item.quantity || 1),
        unit_price: Number(item.price || 0),
      }));
    }
    if (response.data.remark) {
      form.remark = response.data.remark;
    }
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    aiLoading.value = false;
  }
}

function stringifyJson(value) {
  return JSON.stringify(value, null, 2);
}

function formatSpec(spec) {
  if (!spec) return '-';
  return Object.entries(spec)
    .map(([key, value]) => `${key}: ${value}`)
    .join(' / ');
}

function calcDraftTotal(items = []) {
  return items.reduce((sum, item) => sum + (Number(item.unit_price || item.price || 0) * Number(item.quantity || 1)), 0);
}

onMounted(async () => {
  if (route.query.conversation_id) {
    form.conversation_id = Number(route.query.conversation_id);
  }
  if (route.query.user_id) {
    form.user_id = Number(route.query.user_id);
  }
  if (route.query.ticket_id) {
    form.ticket_id = Number(route.query.ticket_id);
  }
  if (route.query.quote_id) {
    queryForm.quoteId = Number(route.query.quote_id);
    await loadDetail();
    return;
  }
  if (route.query.conversation_id) {
    await loadLatestDraftByConversation();
  }
});
</script>

<template>
  <div class="page">
    <h2 class="page-title">报价审核与修改</h2>
    <p class="page-desc">用户在微信小程序上先与 AI 对话生成初步报价草稿，商家端在这里核对 SKU、数量、单价和备注，再保存或发送给客户。</p>

    <div class="grid-2">
      <section class="card">
        <h3 style="margin-top: 0;">AI 重新推荐报价项</h3>
        <div class="form-row">
          <div class="form-item">
            <label>会话 ID</label>
            <input v-model="form.conversation_id" class="input" placeholder="会话 ID" />
          </div>
          <div class="form-item">
            <label>客户 ID</label>
            <input v-model.number="form.user_id" class="input" type="number" min="1" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-item">
            <label>预算（元）</label>
            <input v-model.number="aiForm.budget" class="input" type="number" min="0" />
          </div>
          <div class="form-item">
            <label>候选数量 Top K</label>
            <input v-model.number="aiForm.top_k" class="input" type="number" min="1" max="20" />
          </div>
        </div>

        <div class="toolbar">
          <button class="btn btn-secondary" type="button" :disabled="aiLoading" @click="fillByAiSuggestion">
            {{ aiLoading ? 'AI 分析中...' : 'AI 推荐报价' }}
          </button>
          <button class="btn btn-ghost" type="button" :disabled="loading" @click="loadLatestDraftByConversation">
            {{ loading ? '加载中...' : '读取会话现有草稿' }}
          </button>
        </div>

        <div v-if="aiPlan" style="margin-top: 16px;">
          <div class="kv">
            <span>模型：{{ aiPlan.model }}</span>
            <span>置信度：{{ aiPlan.confidence }}</span>
            <span>推荐总额：¥{{ calcDraftTotal(aiPlan.items).toFixed(2) }}</span>
          </div>
          <div style="margin-top: 12px;">
            <strong>方案摘要</strong>
            <p style="margin: 8px 0 0;">{{ aiPlan.summary }}</p>
          </div>
          <div style="margin-top: 12px;">
            <strong>AI 说明</strong>
            <p class="muted" style="margin: 8px 0 0;">{{ aiPlan.explanation || '-' }}</p>
          </div>
        </div>
      </section>

      <section class="card">
        <h3 style="margin-top: 0;">报价草稿信息</h3>
        <div class="form-row">
          <div class="form-item">
            <label>报价单 ID</label>
            <input v-model="queryForm.quoteId" class="input" placeholder="已有报价单 ID 可直接查询" />
          </div>
          <div class="form-item">
            <label>工单 ID</label>
            <input v-model="form.ticket_id" class="input" placeholder="可为空" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-item">
            <label>报价状态</label>
            <select v-model="form.status" class="select">
              <option value="draft">草稿</option>
              <option value="sent">已发送</option>
              <option value="accepted">已接受</option>
              <option value="rejected">已拒绝</option>
            </select>
          </div>
          <div class="form-item">
            <label>报价备注</label>
            <input v-model="form.remark" class="input" placeholder="例如：实际以现场布线和安装条件为准" />
          </div>
        </div>
        <div class="toolbar">
          <button class="btn btn-secondary" type="button" :disabled="loading" @click="loadDetail">按报价单 ID 查询</button>
          <button class="btn btn-primary" type="button" :disabled="saving" @click="saveQuote('draft')">
            {{ saving ? '保存中...' : (queryForm.quoteId ? '保存草稿修改' : '创建草稿') }}
          </button>
          <button class="btn btn-secondary" type="button" :disabled="saving" @click="saveQuote('sent')">
            {{ saving ? '处理中...' : '审核完成并发送' }}
          </button>
        </div>
      </section>
    </div>

    <div v-if="errorMessage" class="card" style="border: 1px solid #fecaca; background: #fef2f2; color: #991b1b;">
      {{ errorMessage }}
    </div>

    <div class="card">
      <div class="toolbar" style="justify-content: space-between; align-items: center; margin-bottom: 14px;">
        <h3 style="margin: 0;">人工审核的报价项</h3>
        <div class="toolbar">
          <span class="badge">当前合计 ¥{{ calcDraftTotal(form.items).toFixed(2) }}</span>
          <button class="btn btn-ghost" type="button" @click="addItem">新增报价项</button>
        </div>
      </div>

      <div
        v-for="(item, index) in form.items"
        :key="index"
        style="border: 1px solid #eaecf0; border-radius: 14px; padding: 12px; margin-bottom: 12px;"
      >
        <div class="form-row" style="margin-bottom: 0;">
          <div class="form-item">
            <label>SKU ID</label>
            <input v-model.number="item.sku_id" class="input" type="number" min="1" />
          </div>
          <div class="form-item">
            <label>数量</label>
            <input v-model.number="item.quantity" class="input" type="number" min="1" />
          </div>
          <div class="form-item">
            <label>单价</label>
            <input v-model.number="item.unit_price" class="input" type="number" min="0" step="0.01" />
          </div>
        </div>
        <button class="btn btn-ghost" type="button" @click="removeItem(index)">删除这一项</button>
      </div>

      <div v-if="!form.items.length" class="empty">当前没有报价项，可先让 AI 生成一个初步报价，再人工修改。</div>
    </div>

    <div v-if="quoteDetail" class="card">
      <h3 style="margin-top: 0;">当前报价单详情</h3>
      <div class="kv">
        <span>报价单 ID：{{ quoteDetail.id }}</span>
        <span>状态：{{ quoteStatusLabel(quoteDetail.status) }}</span>
        <span>总金额：¥{{ Number(quoteDetail.total_amount).toFixed(2) }}</span>
        <span>客户：{{ quoteDetail.customer?.nickname || '-' }}</span>
      </div>

      <div class="table-wrap" style="margin-top: 16px;">
        <table class="table">
          <thead>
            <tr>
              <th>SKU</th>
              <th>产品</th>
              <th>规格</th>
              <th>数量</th>
              <th>单价</th>
              <th>行金额</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in quoteDetail.items || []" :key="item.id">
              <td>{{ item.sku?.sku_code }}</td>
              <td>
                {{ item.sku?.product?.name }}<br />
                <span class="muted">{{ item.sku?.product?.brand?.name }} / {{ item.sku?.product?.category?.name }}</span>
              </td>
              <td>{{ formatSpec(item.sku?.spec) }}</td>
              <td>{{ item.quantity }}</td>
              <td>¥{{ Number(item.unit_price).toFixed(2) }}</td>
              <td>¥{{ Number(item.line_amount).toFixed(2) }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <details style="margin-top: 16px;">
        <summary class="muted">查看完整报价单 JSON</summary>
        <pre class="json-box">{{ stringifyJson(quoteDetail) }}</pre>
      </details>
    </div>
  </div>
</template>
