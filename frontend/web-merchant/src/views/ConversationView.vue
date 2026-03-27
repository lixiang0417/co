<script setup>
import { onMounted, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import {
  createConversationMessage,
  getAiConversationReply,
  getConversationDetail,
} from '../api/web';
import { getWebSession } from '../utils/auth';

const router = useRouter();
const session = getWebSession();

const queryForm = reactive({
  conversationId: 1,
});

const replyForm = reactive({
  sender: 'staff',
  content: '',
});

const loading = ref(false);
const sending = ref(false);
const aiLoading = ref(false);
const errorMessage = ref('');
const detail = ref(null);
const aiSuggestion = ref(null);

function prettyMeta(meta) {
  if (!meta) return '-';
  return JSON.stringify(meta, null, 2);
}

function senderLabel(sender) {
  switch (sender) {
    case 'staff':
      return '人工顾问';
    case 'system':
      return '系统';
    case 'ai':
      return 'AI';
    case 'user':
      return '客户';
    default:
      return sender || '-';
  }
}

function conversationStatusLabel(status) {
  switch (status) {
    case 'active':
      return '进行中';
    case 'handoff':
      return '待人工接手';
    case 'closed':
      return '已关闭';
    default:
      return status || '-';
  }
}

async function loadConversation() {
  try {
    loading.value = true;
    errorMessage.value = '';
    const response = await getConversationDetail(queryForm.conversationId);
    detail.value = response.data;
  } catch (error) {
    errorMessage.value = error.message;
    detail.value = null;
  } finally {
    loading.value = false;
  }
}

async function sendReply() {
  if (!replyForm.content.trim()) return;

  try {
    sending.value = true;
    errorMessage.value = '';
    await createConversationMessage(queryForm.conversationId, {
      sender: replyForm.sender,
      content: replyForm.content,
      meta: {
        source: 'web_console',
        staff_id: session?.staffId,
        merchant_id: session?.merchantId,
      },
    });
    replyForm.content = '';
    await loadConversation();
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    sending.value = false;
  }
}

async function generateAiSuggestion(saveAsMessage = false) {
  try {
    aiLoading.value = true;
    errorMessage.value = '';
    const response = await getAiConversationReply(queryForm.conversationId, {
      save_as_message: saveAsMessage,
    });
    aiSuggestion.value = response.data;

    if (saveAsMessage && response.data.conversation) {
      detail.value = response.data.conversation;
    } else {
      await loadConversation();
    }
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    aiLoading.value = false;
  }
}

function fillAiReplyAsStaffDraft() {
  const suggestedText = aiSuggestion.value?.suggestion?.assistant_reply || '';
  if (!suggestedText) return;
  replyForm.sender = 'staff';
  replyForm.content = suggestedText;
}

function formatRecommendedItems(items = []) {
  return items
    .map((item) => `SKU#${item.sku_id} × ${item.quantity}${item.reason ? `（${item.reason}）` : ''}`)
    .join('；');
}

function goReviewQuote() {
  const quoteId = detail.value?.latest_quote?.id || aiSuggestion.value?.ai_draft_quote?.id;
  router.push({
    path: '/quotes',
    query: {
      conversation_id: queryForm.conversationId,
      quote_id: quoteId || '',
      user_id: detail.value?.user_id || '',
      ticket_id: aiSuggestion.value?.ticket?.id || detail.value?.latest_quote?.ticket_id || ''
    }
  });
}

onMounted(loadConversation);
</script>

<template>
  <div class="page">
    <h2 class="page-title">AI 对话与人工接手</h2>
    <p class="page-desc">
      小程序用户先与 AI 对话，系统会读取数据库商品生成建议与初步报价；商家端再查看会话、补充人工回复，并进入报价审核页继续修改。
    </p>

    <div class="card">
      <div class="form-row">
        <div class="form-item">
          <label>会话 ID</label>
          <input v-model.number="queryForm.conversationId" class="input" type="number" min="1" />
        </div>
      </div>

      <div class="toolbar">
        <button class="btn btn-primary" type="button" @click="loadConversation">查询会话</button>
        <button class="btn btn-secondary" type="button" :disabled="aiLoading" @click="generateAiSuggestion(false)">
          {{ aiLoading ? 'AI 生成中...' : '重新生成 AI 建议与初步报价' }}
        </button>
        <button class="btn btn-ghost" type="button" :disabled="aiLoading" @click="generateAiSuggestion(true)">
          {{ aiLoading ? '处理中...' : '写入 AI 消息并刷新会话' }}
        </button>
        <button class="btn btn-secondary" type="button" @click="goReviewQuote" :disabled="!detail?.latest_quote && !aiSuggestion?.ai_draft_quote">
          去审核报价
        </button>
      </div>

      <div
        v-if="errorMessage"
        class="tip-box"
        style="margin-top: 16px; border-color: #fecaca; background: #fef2f2; color: #991b1b;"
      >
        {{ errorMessage }}
      </div>
    </div>

    <div v-if="detail?.latest_quote" class="card">
      <div class="toolbar" style="justify-content: space-between; align-items: center;">
        <div>
          <h3 style="margin: 0 0 8px;">当前会话最新报价草稿</h3>
          <div class="kv">
            <span>报价单 ID：{{ detail.latest_quote.id }}</span>
            <span>状态：{{ detail.latest_quote.status }}</span>
            <span>总金额：¥{{ Number(detail.latest_quote.total_amount).toFixed(2) }}</span>
          </div>
        </div>
        <button class="btn btn-primary" type="button" @click="goReviewQuote">进入人工审核</button>
      </div>
      <p class="muted" style="margin-top: 10px;">{{ detail.latest_quote.remark || '暂无备注' }}</p>
    </div>

    <div v-if="aiSuggestion" class="card">
      <div class="toolbar" style="justify-content: space-between; align-items: flex-start;">
        <div>
          <h3 style="margin: 0 0 8px;">AI 导购建议</h3>
          <div class="kv">
            <span>模型：{{ aiSuggestion.suggestion?.model || '-' }}</span>
            <span>置信度：{{ aiSuggestion.suggestion?.confidence ?? '-' }}</span>
            <span>建议转人工：{{ aiSuggestion.suggestion?.should_handoff ? '是' : '否' }}</span>
          </div>
        </div>
        <button class="btn btn-secondary" type="button" @click="fillAiReplyAsStaffDraft">
          填入人工回复草稿
        </button>
      </div>

      <div style="margin-top: 14px;">
        <strong>AI 回复内容</strong>
        <p style="margin: 8px 0 0;">{{ aiSuggestion.suggestion?.assistant_reply || '-' }}</p>
      </div>

      <div style="margin-top: 14px;">
        <strong>会话摘要</strong>
        <p class="muted" style="margin: 8px 0 0;">{{ aiSuggestion.suggestion?.summary || '-' }}</p>
      </div>

      <div style="margin-top: 14px;">
        <strong>AI 推荐报价项</strong>
        <p class="muted" style="margin: 8px 0 0;">{{ formatRecommendedItems(aiSuggestion.quote_suggestion?.items || aiSuggestion.suggestion?.recommended_items || []) || '暂无推荐 SKU' }}</p>
      </div>

      <div v-if="aiSuggestion.ai_draft_quote" class="tip-box" style="margin-top: 14px;">
        已生成 AI 初步报价草稿：报价单 ID = {{ aiSuggestion.ai_draft_quote.id }}，总金额：¥{{ Number(aiSuggestion.ai_draft_quote.total_amount).toFixed(2) }}
      </div>

      <div v-if="aiSuggestion.ticket" class="tip-box" style="margin-top: 14px;">
        已自动生成或复用工单：工单 ID = {{ aiSuggestion.ticket.id }}，状态：{{ aiSuggestion.ticket.status }}
      </div>
    </div>

    <div v-if="detail" class="grid-2">
      <section class="card">
        <h3 style="margin-top: 0;">会话信息</h3>
        <div class="kv"><span>会话 ID：{{ detail.id }}</span><span>商家 ID：{{ detail.merchant_id }}</span></div>
        <div class="kv"><span>客户 ID：{{ detail.user_id }}</span><span>状态：{{ conversationStatusLabel(detail.status) }}</span></div>
        <div class="kv">
          <span>客户昵称：{{ detail.customer?.nickname || '-' }}</span>
          <span>手机号：{{ detail.customer?.phone || '-' }}</span>
        </div>
        <div style="margin-top: 14px;">
          <strong>摘要</strong>
          <p class="muted" style="margin: 8px 0 0;">{{ detail.summary || '暂无摘要' }}</p>
        </div>
      </section>

      <section class="card">
        <h3 style="margin-top: 0;">人工回复</h3>
        <div class="form-row">
          <div class="form-item">
            <label>消息发送身份</label>
            <select v-model="replyForm.sender" class="select">
              <option value="staff">人工顾问</option>
              <option value="system">系统</option>
              <option value="ai">AI</option>
            </select>
          </div>
        </div>
        <div class="form-item">
          <label>回复内容</label>
          <textarea
            v-model="replyForm.content"
            class="textarea"
            placeholder="例如：您好，我是设计师小李，已收到您的需求，我会基于 AI 初稿再核对并补充正式报价。"
          />
        </div>
        <div class="toolbar" style="margin-top: 14px;">
          <button class="btn btn-primary" type="button" :disabled="sending" @click="sendReply">
            {{ sending ? '发送中...' : '发送消息' }}
          </button>
        </div>
      </section>
    </div>

    <div class="card">
      <h3 style="margin-top: 0;">消息记录</h3>
      <div v-if="loading" class="empty">加载中...</div>
      <div v-else-if="!detail?.messages?.length" class="empty">当前会话暂无消息</div>
      <div v-else class="message-list">
        <article
          v-for="message in detail.messages"
          :key="message.id"
          class="message-item"
          :class="message.sender"
        >
          <div class="message-head">
            <span>{{ senderLabel(message.sender) }}</span>
            <span>{{ message.created_at }}</span>
          </div>
          <div>{{ message.content }}</div>
          <details style="margin-top: 8px;">
            <summary class="muted">查看元数据</summary>
            <pre class="pre-box">{{ prettyMeta(message.meta) }}</pre>
          </details>
        </article>
      </div>
    </div>
  </div>
</template>
