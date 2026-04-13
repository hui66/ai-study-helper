<template>
  <div class="study-panel">
    <!-- 文章摘要 -->
    <div class="card summary-card">
      <h2>文章学习</h2>
      <p class="desc">请仔细阅读以下内容摘要，学习完成后点击"进入考试"</p>

      <p v-if="sourceUrl" class="source-link">
        原文链接：<a :href="sourceUrl" target="_blank" rel="noopener noreferrer">{{ sourceUrl }}</a>
      </p>

      <div v-if="hasTranslation" class="tabs">
        <button
          class="tab"
          :class="{ active: activeTab === 'summary' }"
          @click="activeTab = 'summary'"
        >
          AI 摘要
        </button>
        <button
          class="tab"
          :class="{ active: activeTab === 'translation' }"
          @click="activeTab = 'translation'"
        >
          原文翻译
        </button>
      </div>

      <div
        v-if="!hasTranslation || activeTab === 'summary'"
        class="summary-content"
        v-html="formattedSummary"
      ></div>
      <div
        v-if="hasTranslation && activeTab === 'translation'"
        class="summary-content"
        v-html="formattedTranslation"
      ></div>
    </div>

    <!-- 操作按钮 -->
    <div class="actions">
      <button class="btn-secondary" @click="$emit('back')">
        返回
      </button>
      <button
        class="btn-primary"
        :disabled="generating"
        @click="handleStartExam"
      >
        {{ generating ? '正在出题...' : '进入考试' }}
      </button>
    </div>

    <p v-if="error" class="error">{{ error }}</p>

    <div v-if="generating" class="loading">
      <div class="spinner"></div>
      <p>AI 正在根据文章内容出题，请稍候...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { generateQuizFromText } from '../api.js'

const props = defineProps({
  summary: { type: String, required: true },
  articleText: { type: String, required: true },
  sourceUrl: { type: String, default: '' },
  translation: { type: String, default: '' }
})

const emit = defineEmits(['back', 'start-exam'])

const generating = ref(false)
const error = ref('')
const activeTab = ref('summary')

const formattedSummary = computed(() => {
  return props.summary
    .replace(/\n/g, '<br>')
    .replace(/(#{1,3}\s?.+?)(<br>|$)/g, '<strong>$1</strong>')
})

const formattedTranslation = computed(() => {
  return props.translation
    .replace(/\n/g, '<br>')
})

const hasTranslation = computed(() => !!props.translation)

async function handleStartExam() {
  generating.value = true
  error.value = ''

  try {
    const data = await generateQuizFromText(props.articleText)
    emit('start-exam', data)
  } catch (e) {
    error.value = e.message || '出题失败，请重试'
  } finally {
    generating.value = false
  }
}
</script>

<style scoped>
.summary-card {
  background: #fff;
  border-radius: 12px;
  padding: 32px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

h2 {
  font-size: 20px;
  margin-bottom: 8px;
  color: #1a1a2e;
}

.desc {
  font-size: 14px;
  color: #888;
  margin-bottom: 24px;
}

.summary-content {
  font-size: 15px;
  line-height: 1.8;
  color: #333;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e8e8e8;
  max-height: 60vh;
  overflow-y: auto;
}

.source-link {
  font-size: 14px;
  color: #666;
  margin-bottom: 16px;
  word-break: break-all;
}

.source-link a {
  color: #4361ee;
  text-decoration: none;
}

.source-link a:hover {
  text-decoration: underline;
}

.tabs {
  display: flex;
  gap: 0;
  margin-bottom: 16px;
  border-bottom: 2px solid #e8e8e8;
}

.tab {
  padding: 10px 20px;
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  margin-bottom: -2px;
  font-size: 14px;
  color: #888;
  cursor: pointer;
  transition: all 0.2s;
}

.tab:hover {
  color: #333;
}

.tab.active {
  color: #4361ee;
  border-bottom-color: #4361ee;
  font-weight: 600;
}

.actions {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
  gap: 12px;
}

.btn-primary,
.btn-secondary {
  padding: 12px 28px;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary {
  background: #4361ee;
  color: #fff;
  margin-left: auto;
}

.btn-primary:hover:not(:disabled) {
  background: #3a56d4;
}

.btn-primary:disabled {
  background: #a5b4fc;
  cursor: not-allowed;
}

.btn-secondary {
  background: #f5f5f5;
  color: #666;
}

.btn-secondary:hover {
  background: #e8e8e8;
}

.error {
  margin-top: 16px;
  padding: 12px;
  background: #fff2f0;
  border: 1px solid #ffccc7;
  border-radius: 8px;
  color: #cf1322;
  font-size: 14px;
  text-align: center;
}

.loading {
  margin-top: 24px;
  text-align: center;
  color: #888;
  font-size: 14px;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #e8e8e8;
  border-top-color: #4361ee;
  border-radius: 50%;
  margin: 0 auto 12px;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
