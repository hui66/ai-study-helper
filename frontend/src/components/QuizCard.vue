<template>
  <div class="quiz-card">
    <!-- 进度条 -->
    <div class="progress-bar">
      <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
    </div>
    <p class="progress-text">第 {{ currentIndex + 1 }} / {{ total }} 题</p>

    <!-- 题目卡片 -->
    <div class="card">
      <h3 class="question">{{ currentQuestion.question }}</h3>

      <div class="options">
        <label
          v-for="opt in currentQuestion.options"
          :key="opt"
          class="option"
          :class="{ selected: answers[currentIndex] === optionLetter(opt) }"
        >
          <input
            type="radio"
            :name="'q' + currentIndex"
            :value="optionLetter(opt)"
            v-model="answers[currentIndex]"
          />
          <span class="option-text">{{ opt }}</span>
        </label>
      </div>
    </div>

    <!-- 操作按钮 -->
    <div class="actions">
      <button
        class="btn-secondary"
        :disabled="currentIndex === 0"
        @click="prev"
      >
        上一题
      </button>

      <button
        v-if="currentIndex < total - 1"
        class="btn-primary"
        :disabled="!answers[currentIndex]"
        @click="next"
      >
        下一题
      </button>

      <button
        v-else
        class="btn-submit"
        :disabled="answeredCount < total"
        @click="handleSubmit"
      >
        {{ answeredCount < total ? `还有 ${total - answeredCount} 题未答` : '提交答案' }}
      </button>
    </div>

    <!-- 题目导航 -->
    <div class="nav-dots">
      <button
        v-for="(q, i) in questions"
        :key="i"
        class="dot"
        :class="{
          active: i === currentIndex,
          answered: answers[i]
        }"
        @click="currentIndex = i"
      >
        {{ i + 1 }}
      </button>
    </div>

    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { submitQuiz } from '../api.js'

const props = defineProps({
  questions: { type: Array, required: true }
})

const emit = defineEmits(['submitted'])

const currentIndex = ref(0)
const answers = ref(Array(props.questions.length).fill(''))
const error = ref('')
const submitting = ref(false)

const total = computed(() => props.questions.length)
const currentQuestion = computed(() => props.questions[currentIndex.value])
const progressPercent = computed(() => ((currentIndex.value + 1) / total.value) * 100)
const answeredCount = computed(() => answers.value.filter(a => a).length)

function optionLetter(opt) {
  return opt.charAt(0).toUpperCase()
}

function prev() {
  if (currentIndex.value > 0) currentIndex.value--
}

function next() {
  if (currentIndex.value < total.value - 1) currentIndex.value++
}

async function handleSubmit() {
  if (answeredCount.value < total.value) return

  submitting.value = true
  error.value = ''

  try {
    const data = await submitQuiz(props.questions, answers.value)
    emit('submitted', data)
  } catch (e) {
    error.value = e.message || '提交失败，请重试'
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.progress-bar {
  height: 4px;
  background: #e8e8e8;
  border-radius: 2px;
  margin-bottom: 8px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #4361ee;
  border-radius: 2px;
  transition: width 0.3s;
}

.progress-text {
  text-align: center;
  font-size: 13px;
  color: #888;
  margin-bottom: 16px;
}

.card {
  background: #fff;
  border-radius: 12px;
  padding: 28px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.question {
  font-size: 17px;
  line-height: 1.6;
  color: #1a1a2e;
  margin-bottom: 24px;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.option {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.option:hover {
  border-color: #4361ee;
  background: #f0f4ff;
}

.option.selected {
  border-color: #4361ee;
  background: #eef2ff;
}

.option input[type="radio"] {
  margin-right: 12px;
  accent-color: #4361ee;
}

.option-text {
  font-size: 15px;
  line-height: 1.5;
}

.actions {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
  gap: 12px;
}

.btn-primary,
.btn-secondary,
.btn-submit {
  padding: 10px 24px;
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

.btn-secondary {
  background: #f5f5f5;
  color: #666;
}

.btn-secondary:hover:not(:disabled) {
  background: #e8e8e8;
}

.btn-submit {
  background: #52c41a;
  color: #fff;
  margin-left: auto;
}

.btn-submit:hover:not(:disabled) {
  background: #45a515;
}

.btn-primary:disabled,
.btn-secondary:disabled,
.btn-submit:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.nav-dots {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  margin-top: 20px;
}

.dot {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 1px solid #d9d9d9;
  background: #fff;
  font-size: 12px;
  color: #999;
  cursor: pointer;
  transition: all 0.2s;
}

.dot.active {
  border-color: #4361ee;
  color: #4361ee;
  font-weight: bold;
}

.dot.answered {
  background: #4361ee;
  border-color: #4361ee;
  color: #fff;
}

.dot.answered.active {
  background: #3a56d4;
  border-color: #3a56d4;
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
</style>
