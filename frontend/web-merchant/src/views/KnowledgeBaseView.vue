<script setup>
import { ref } from 'vue';
import { reindexKnowledgeBase } from '../api/web';

const loading = ref(false);
const result = ref(null);
const error = ref('');

async function runReindex(reset = false) {
  loading.value = true;
  error.value = '';
  try {
    const { data } = await reindexKnowledgeBase({ reset });
    result.value = data?.data || data;
  } catch (e) {
    error.value = e?.response?.data?.message || e?.message || '索引更新失败';
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <el-card shadow="never" style="margin-bottom: 16px;">
    <template #header>
      <div style="display:flex;align-items:center;justify-content:space-between;">
        <div style="font-weight:700;">知识库与向量索引（RAG）</div>
        <div>
          <el-button type="primary" :loading="loading" @click="runReindex(false)">增量更新索引</el-button>
          <el-button type="danger" plain :loading="loading" @click="runReindex(true)">重建索引（清空后重建）</el-button>
        </div>
      </div>
    </template>

    <el-alert
      type="info"
      show-icon
      title="说明"
      description="用于把商家的产品库 + FAQ 文档写入向量数据库（ChromaDB），让 AI 回复更严格地基于商家私有数据，减少幻觉。首次部署建议先点击重建索引。"
    />

    <div style="margin-top:12px;">
      <el-text type="danger" v-if="error">{{ error }}</el-text>

      <el-descriptions v-if="result" :column="2" border style="margin-top:12px;">
        <el-descriptions-item label="状态">{{ result.ok ? '成功' : '失败' }}</el-descriptions-item>
        <el-descriptions-item label="商家ID">{{ result.merchant_id }}</el-descriptions-item>
        <el-descriptions-item label="索引条目">{{ result.indexed }}</el-descriptions-item>
        <el-descriptions-item label="产品数量">{{ result.products }}</el-descriptions-item>
        <el-descriptions-item label="FAQ数量">{{ result.faqs }}</el-descriptions-item>
        <el-descriptions-item label="存储目录">{{ result.persist_dir }}</el-descriptions-item>
        <el-descriptions-item label="集合名">{{ result.collection }}</el-descriptions-item>
      </el-descriptions>
    </div>
  </el-card>

  <el-card shadow="never">
    <template #header>
      <div style="font-weight:700;">建议的操作流程</div>
    </template>
    <ol style="margin:0; padding-left:18px; line-height:1.8;">
      <li>初始化/导入商品库（brands/categories/products/skus/product_images）。</li>
      <li>进入本页面点击“重建索引”。</li>
      <li>让用户在小程序对话，AI 会优先使用向量检索片段 + 数据库 SKU 信息回答。</li>
      <li>需要人工审核时，系统会自动生成工单与报价草稿，商家可在“报价审核”里修正后发送。</li>
    </ol>
  </el-card>
</template>
