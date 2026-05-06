<script setup>
import { onBeforeUnmount, onMounted, reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import {
  createConversationMessage,
  getAiConversationReply,
  getConversationDetail,
  createTicket,
  setConversationHumanTakeover
} from '../api/web';
import { getWebSession } from '../utils/auth';

const route = useRoute();
const router = useRouter();
const session = getWebSession();

const conversationId = ref(Number(route.params.id));
const loading = ref(false);
const sending = ref(false);
const aiLoading = ref(false);
const takeoverLoading = ref(false);
const errorMessage = ref('');

const detail = ref(null);
const aiSuggestion = ref(null);

const replyForm = reactive({
  content: ''
});
let pollTimer = null;

const ticketDialog = ref(false);
const ticketForm = reactive({
  assigned_to: session?.user_id || session?.staffId || null,
  reason: 'AI 置信度不足/客户要求正式报价，建议人工接手',
  payloadJson: '{\n  "note": "请核对布线条件与现场安装"\n}'
});

function senderLabel(sender) {
  return sender === 'user' ? '客户' : sender === 'ai' ? 'AI' : sender === 'staff' ? '人工顾问' : sender === 'system' ? '系统' : sender;
}

function statusLabel(status) {
  return status === 'active' ? '进行中' : status === 'handoff' ? '待人工接手' : status === 'closed' ? '已关闭' : status;
}

function statusTagType(status) {
  if (status === 'handoff') return 'warning';
  if (status === 'active') return 'success';
  if (status === 'closed') return 'info';
  return '';
}

async function load(options = {}) {
  try {
    if (!options.silent) {
      loading.value = true;
    }
    errorMessage.value = '';
    const res = await getConversationDetail(conversationId.value);
    detail.value = res.data;
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '加载失败';
    detail.value = null;
  } finally {
    if (!options.silent) {
      loading.value = false;
    }
  }
}

async function toggleHumanTakeover(enabled) {
  try {
    takeoverLoading.value = true;
    errorMessage.value = '';
    const res = await setConversationHumanTakeover(conversationId.value, {
      is_human_taken_over: enabled
    });
    detail.value = res.data;
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '接管状态更新失败';
  } finally {
    takeoverLoading.value = false;
  }
}

async function sendStaffReply() {
  if (!replyForm.content.trim()) return;
  try {
    sending.value = true;
    await createConversationMessage(conversationId.value, {
      sender: 'staff',
      content: replyForm.content,
      meta: { source: 'web_console', staff_id: session?.user_id || session?.staffId }
    });
    replyForm.content = '';
    await load();
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '发送失败';
  } finally {
    sending.value = false;
  }
}

async function generateAi(saveAsMessage = false) {
  try {
    aiLoading.value = true;
    errorMessage.value = '';
    const res = await getAiConversationReply(conversationId.value, { save_as_message: saveAsMessage });
    aiSuggestion.value = res.data;
    await load();
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || 'AI 生成失败';
  } finally {
    aiLoading.value = false;
  }
}

function fillDraftFromAi() {
  const txt = aiSuggestion.value?.suggestion?.assistant_reply || '';
  if (txt) replyForm.content = txt;
}

function goReviewQuote() {
  const quoteId = detail.value?.latest_quote?.id || aiSuggestion.value?.ai_draft_quote?.id;
  router.push({
    path: '/quotes/editor',
    query: {
      conversation_id: conversationId.value,
      quote_id: quoteId || '',
      user_id: detail.value?.user_id || '',
      ticket_id: aiSuggestion.value?.ticket?.id || detail.value?.latest_quote?.ticket_id || ''
    }
  });
}

function parsePayload() {
  try {
    const s = String(ticketForm.payloadJson || '').trim();
    if (!s) return null;
    return JSON.parse(s);
  } catch {
    return null;
  }
}

async function createTicketFromConversation() {
  try {
    const res = await createTicket({
      conversation_id: conversationId.value,
      assigned_to: ticketForm.assigned_to ? Number(ticketForm.assigned_to) : null,
      status: 'open',
      reason: ticketForm.reason || null,
      payload: parsePayload()
    });
    ticketDialog.value = false;
    aiSuggestion.value = aiSuggestion.value || {};
    aiSuggestion.value.ticket = res.data;
    await load();
  } catch (e) {
    errorMessage.value = e?.response?.data?.message || e?.message || '创建工单失败';
  }
}

onMounted(() => {
  load();
  pollTimer = window.setInterval(() => load({ silent: true }), 3000);
});

onBeforeUnmount(() => {
  if (pollTimer) {
    window.clearInterval(pollTimer);
  }
});
</script>

<template>
  <div>
    <el-page-header :content="`会话 #${conversationId}`" @back="$router.back()" style="margin-bottom: 12px;" />

    <el-alert v-if="errorMessage" type="error" :title="errorMessage" show-icon style="margin-bottom: 12px;" />

    <el-card shadow="never" style="margin-bottom: 12px;">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
        <div>
          <div style="font-size:16px; font-weight:800;">{{ detail?.customer?.nickname || '客户' }}（{{ detail?.customer?.phone || '-' }}）</div>
          <div style="font-size:12px; color:#666; margin-top:4px;">
            状态：
            <el-tag :type="statusTagType(detail?.status)" effect="light">{{ statusLabel(detail?.status) }}</el-tag>
            <el-tag v-if="detail?.is_human_taken_over" type="danger" effect="dark" style="margin-left:8px;">人工接管中</el-tag>
            <span style="margin-left:10px;">摘要：{{ detail?.summary || '暂无' }}</span>
          </div>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap; justify-content:flex-end;">
          <el-button
            :type="detail?.is_human_taken_over ? 'info' : 'danger'"
            plain
            :loading="takeoverLoading"
            @click="toggleHumanTakeover(!detail?.is_human_taken_over)"
          >
            {{ detail?.is_human_taken_over ? '取消接管' : '接管此会话' }}
          </el-button>
          <el-button type="primary" :loading="aiLoading" @click="generateAi(false)">AI 生成建议</el-button>
          <el-button :loading="aiLoading" @click="generateAi(true)">写入 AI 消息</el-button>
          <el-button type="warning" plain @click="ticketDialog=true">转工单</el-button>
          <el-button type="success" plain :disabled="!detail?.latest_quote && !aiSuggestion?.ai_draft_quote" @click="goReviewQuote">审核报价</el-button>
        </div>
      </div>

      <div v-if="detail?.latest_quote" style="margin-top: 10px;">
        <el-tag type="success" effect="plain">最新报价：#{{ detail.latest_quote.id }} · {{ detail.latest_quote.status }} · ¥{{ Number(detail.latest_quote.total_amount || 0).toFixed(2) }}</el-tag>
      </div>
    </el-card>

    <el-row :gutter="12">
      <el-col :xs="24" :md="14">
        <el-card shadow="never">
          <template #header>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:800;">消息记录</span>
              <el-button size="small" @click="load" :loading="loading">刷新</el-button>
            </div>
          </template>

          <el-skeleton :loading="loading" animated>
            <template #default>
              <div v-if="!detail?.messages?.length" style="color:#999;">暂无消息</div>
              <el-timeline v-else>
                <el-timeline-item
                  v-for="m in detail.messages"
                  :key="m.id"
                  :timestamp="m.created_at"
                  :type="m.sender==='user' ? 'primary' : m.sender==='ai' ? 'success' : m.sender==='staff' ? 'warning' : 'info'"
                >
                  <div style="font-weight:700; margin-bottom:6px;">{{ senderLabel(m.sender) }}</div>
                  <div style="white-space:pre-wrap; line-height:1.6;">{{ m.content }}</div>
                </el-timeline-item>
              </el-timeline>
            </template>
          </el-skeleton>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="10">
        <el-card shadow="never" style="margin-bottom: 12px;">
          <template #header>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:800;">人工回复</span>
              <el-button size="small" type="primary" :loading="sending" @click="sendStaffReply">发送</el-button>
            </div>
          </template>

          <el-input
            v-model="replyForm.content"
            type="textarea"
            :rows="8"
            placeholder="例如：您好，我是设计师/销售，已收到需求，我会基于 AI 初稿核对并给出正式报价。"
          />
          <div style="display:flex; justify-content:space-between; margin-top:8px;">
            <el-button size="small" @click="replyForm.content=''">清空</el-button>
            <el-button size="small" type="success" plain :disabled="!aiSuggestion?.suggestion?.assistant_reply" @click="fillDraftFromAi">使用 AI 建议填充</el-button>
          </div>
        </el-card>

        <el-card v-if="aiSuggestion" shadow="never">
          <template #header>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <span style="font-weight:800;">AI 建议概览</span>
              <el-tag :type="aiSuggestion.suggestion?.should_handoff ? 'warning' : 'success'" effect="light">
                {{ aiSuggestion.suggestion?.should_handoff ? '建议转人工' : '可继续 AI' }}
              </el-tag>
            </div>
          </template>
          <div style="font-size:13px; line-height:1.6; white-space:pre-wrap;">{{ aiSuggestion.suggestion?.assistant_reply || '-' }}</div>
          <el-divider />
          <div style="font-size:12px; color:#666;">摘要（商家侧）：{{ aiSuggestion.suggestion?.summary || '-' }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="ticketDialog" title="转为工单" width="560px">
      <el-form label-width="110px">
        <el-form-item label="分配给员工ID">
          <el-input v-model="ticketForm.assigned_to" placeholder="可留空" />
        </el-form-item>
        <el-form-item label="触发原因">
          <el-input v-model="ticketForm.reason" />
        </el-form-item>
        <el-form-item label="附加信息(JSON)">
          <el-input v-model="ticketForm.payloadJson" type="textarea" :rows="6" />
          <div style="font-size:12px; color:#999; margin-top:6px;">JSON 写错也能提交（会自动置空）。</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="ticketDialog=false">取消</el-button>
        <el-button type="primary" @click="createTicketFromConversation">创建工单</el-button>
      </template>
    </el-dialog>
  </div>
</template>
