<template>
  <div class="url-input">
    <div class="card">
      <h2>输入文章网址</h2>
      <p class="desc">粘贴一篇文章的链接，AI 将为你生成学习摘要</p>

      <div class="input-group">
        <input
          v-model="url"
          type="url"
          placeholder="https://example.com/article"
          :disabled="loading"
          @keydown.enter="handleFetch"
        />
        <button
          class="btn-primary"
          :disabled="loading || !url.trim()"
          @click="handleFetch"
        >
          {{ loading ? '处理中...' : '开始学习' }}
        </button>
      </div>

      <p v-if="error" class="error">{{ error }}</p>

      <div v-if="loading" class="progress-panel">
        <div class="progress-list">
          <div
            v-for="(item, i) in progressMessages"
            :key="i"
            class="progress-item done"
          >
            <span class="icon">✓</span>
            <span>{{ item }}</span>
          </div>
          <div v-if="currentMessage" class="progress-item active">
            <div class="spinner-sm"></div>
            <span>{{ currentMessage }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { summarizeArticle } from '../api.js'

const emit = defineEmits(['summarized'])

const url = ref('')
const loading = ref(false)
const error = ref('')
const progressMessages = ref([])
const currentMessage = ref('')

async function handleFetch() {
  const trimmed = url.value.trim()
  if (!trimmed) return

  loading.value = true
  error.value = ''
  progressMessages.value = []
  currentMessage.value = ''

  try {
    const data = await summarizeArticle(trimmed, (event) => {
      if (event.step === 'done') {
        currentMessage.value = ''
        return
      }
      // 将上一个当前步骤移到已完成列表
      if (currentMessage.value) {
        progressMessages.value.push(currentMessage.value)
      }
      currentMessage.value = event.message
    })

    if (currentMessage.value) {
      progressMessages.value.push(currentMessage.value)
    }
    currentMessage.value = ''
    emit('summarized', data)
  } catch (e) {
    error.value = e.message || '操作失败，请检查网址后重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.card {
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

.input-group {
  display: flex;
  gap: 12px;
}

input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  font-size: 15px;
  outline: none;
  transition: border-color 0.2s;
}

input:focus {
  border-color: #4361ee;
}

input:disabled {
  background: #f5f5f5;
}

.btn-primary {
  padding: 12px 24px;
  background: #4361ee;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.2s;
}

.btn-primary:hover:not(:disabled) {
  background: #3a56d4;
}

.btn-primary:disabled {
  background: #a5b4fc;
  cursor: not-allowed;
}

.error {
  margin-top: 16px;
  padding: 12px;
  background: #fff2f0;
  border: 1px solid #ffccc7;
  border-radius: 8px;
  color: #cf1322;
  font-size: 14px;
}

.progress-panel {
  margin-top: 24px;
}

.progress-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.progress-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  padding: 6px 0;
}

.progress-item.done {
  color: #52c41a;
}

.progress-item.done .icon {
  font-size: 14px;
  flex-shrink: 0;
}

.progress-item.active {
  color: #4361ee;
  font-weight: 500;
}

.spinner-sm {
  width: 16px;
  height: 16px;
  border: 2px solid #e8e8e8;
  border-top-color: #4361ee;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  flex-shrink: 0;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
