<script setup>
import { reactive, ref } from 'vue';
import { createTicket, getTicketDetail } from '../api/web';
import { getWebSession } from '../utils/auth';

const session = getWebSession();

const createForm = reactive({
  merchant_id: session?.merchantId || 1,
  conversation_id: 1,
  assigned_to: session?.staffId || 2,
  status: 'open',
  reason: '客户要求报价且零火不确定',
  payloadJson: JSON.stringify(
    {
      budget: 5000,
      house_type: '两房一厅',
      need: ['客厅主灯智能化', '走廊人体感应联动'],
      question: '是否需要零火线，整体报价',
    },
    null,
    2
  ),
});

const queryForm = reactive({
  ticketId: 1,
});

const creating = ref(false);
const loading = ref(false);
const errorMessage = ref('');
const createdTicket = ref(null);
const ticketDetail = ref(null);

function ticketStatusLabel(status) {
  switch (status) {
    case 'open':
      return '待处理';
    case 'in_progress':
      return '处理中';
    case 'resolved':
      return '已解决';
    case 'closed':
      return '已关闭';
    default:
      return status || '-';
  }
}

function parsePayloadJson() {
  if (!createForm.payloadJson.trim()) return null;
  return JSON.parse(createForm.payloadJson);
}

async function submitCreate() {
  try {
    creating.value = true;
    errorMessage.value = '';
    const response = await createTicket({
      merchant_id: Number(createForm.merchant_id),
      conversation_id: Number(createForm.conversation_id),
      assigned_to: createForm.assigned_to ? Number(createForm.assigned_to) : null,
      status: createForm.status,
      reason: createForm.reason || null,
      payload: parsePayloadJson(),
    });

    createdTicket.value = response.data;
    queryForm.ticketId = response.data.id;
    await loadDetail();
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    creating.value = false;
  }
}

async function loadDetail() {
  try {
    loading.value = true;
    errorMessage.value = '';
    const response = await getTicketDetail(queryForm.ticketId);
    ticketDetail.value = response.data;
  } catch (error) {
    errorMessage.value = error.message;
    ticketDetail.value = null;
  } finally {
    loading.value = false;
  }
}

function stringifyJson(value) {
  return JSON.stringify(value, null, 2);
}
</script>

<template>
  <div class="page">
    <h2 class="page-title">转人工工单</h2>
    <p class="page-desc">当 AI 判断需要人工接手时，商家后台可把会话转为工单并分配给设计师或销售跟进。</p>

    <div class="grid-2">
      <section class="card">
        <h3 style="margin-top: 0;">创建工单</h3>

        <div class="form-row">
          <div class="form-item">
            <label>商家 ID</label>
            <input v-model.number="createForm.merchant_id" class="input" type="number" min="1" />
          </div>
          <div class="form-item">
            <label>会话 ID</label>
            <input v-model.number="createForm.conversation_id" class="input" type="number" min="1" />
          </div>
        </div>

        <div class="form-row">
          <div class="form-item">
            <label>分配给员工 ID</label>
            <input v-model.number="createForm.assigned_to" class="input" type="number" min="1" />
          </div>
          <div class="form-item">
            <label>工单状态</label>
            <select v-model="createForm.status" class="select">
              <option value="open">待处理</option>
              <option value="in_progress">处理中</option>
              <option value="resolved">已解决</option>
              <option value="closed">已关闭</option>
            </select>
          </div>
        </div>

        <div class="form-item">
          <label>触发原因</label>
          <input v-model="createForm.reason" class="input" placeholder="例如：客户要求报价且零火不确定" />
        </div>

        <div class="form-item" style="margin-top: 14px;">
          <label>工单附加信息（JSON）</label>
          <textarea v-model="createForm.payloadJson" class="textarea" />
        </div>

        <div class="toolbar" style="margin-top: 14px;">
          <button class="btn btn-primary" type="button" :disabled="creating" @click="submitCreate">
            {{ creating ? '创建中...' : '创建工单' }}
          </button>
          <span class="muted">接口：创建人工工单</span>
        </div>
      </section>

      <section class="card">
        <h3 style="margin-top: 0;">查询工单详情</h3>

        <div class="form-row">
          <div class="form-item">
            <label>工单 ID</label>
            <input v-model.number="queryForm.ticketId" class="input" type="number" min="1" />
          </div>
        </div>

        <div class="toolbar">
          <button class="btn btn-secondary" type="button" :disabled="loading" @click="loadDetail">
            {{ loading ? '查询中...' : '查询工单' }}
          </button>
        </div>

        <div v-if="ticketDetail" style="margin-top: 16px;">
          <div class="kv">
            <span>工单 ID：{{ ticketDetail.id }}</span>
            <span>状态：{{ ticketStatusLabel(ticketDetail.status) }}</span>
            <span>商家 ID：{{ ticketDetail.merchant_id }}</span>
          </div>
          <div class="kv" style="margin-top: 8px;">
            <span>会话 ID：{{ ticketDetail.conversation_id }}</span>
            <span>分配给：{{ ticketDetail.assignee?.nickname || '-' }}</span>
            <span>电话：{{ ticketDetail.assignee?.phone || '-' }}</span>
          </div>
          <div style="margin-top: 12px;">
            <strong>触发原因</strong>
            <p class="muted" style="margin: 8px 0 0;">{{ ticketDetail.reason || '-' }}</p>
          </div>
          <div style="margin-top: 12px;">
            <strong>工单附加信息</strong>
            <pre class="json-box">{{ stringifyJson(ticketDetail.payload) }}</pre>
          </div>
        </div>
      </section>
    </div>

    <div v-if="errorMessage" class="card" style="border: 1px solid #fecaca; background: #fef2f2; color: #991b1b;">
      {{ errorMessage }}
    </div>

    <div v-if="createdTicket" class="card">
      <h3 style="margin-top: 0;">最近一次创建结果</h3>
      <pre class="json-box">{{ stringifyJson(createdTicket) }}</pre>
    </div>
  </div>
</template>
