<template>
  <div class="app">
    <header class="header">
      <h1>AI Study Helper</h1>
      <p class="subtitle">输入文章网址，AI 生成学习摘要，学完再考试</p>
    </header>

    <main class="main">
      <!-- 第1步：输入URL -->
      <UrlInput
        v-if="step === 'input'"
        @summarized="onSummarized"
      />

      <!-- 第2步：学习摘要 -->
      <StudyPanel
        v-else-if="step === 'study'"
        :summary="summary"
        :article-text="articleText"
        :source-url="sourceUrl"
        :translation="translation"
        @back="goBack"
        @start-exam="onStartExam"
      />

      <!-- 第3步：答题 -->
      <QuizCard
        v-else-if="step === 'quiz'"
        :questions="questions"
        @submitted="onSubmitted"
      />

      <!-- 第4步：查看结果 -->
      <ResultPanel
        v-else-if="step === 'result'"
        :result="result"
        @restart="restart"
      />
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import UrlInput from './components/UrlInput.vue'
import StudyPanel from './components/StudyPanel.vue'
import QuizCard from './components/QuizCard.vue'
import ResultPanel from './components/ResultPanel.vue'

const step = ref('input')
const summary = ref('')
const articleText = ref('')
const sourceUrl = ref('')
const translation = ref('')
const questions = ref([])
const result = ref(null)

function onSummarized(data) {
  summary.value = data.summary
  articleText.value = data.article_text
  sourceUrl.value = data.url || ''
  translation.value = data.translation || ''
  step.value = 'study'
}

function goBack() {
  summary.value = ''
  articleText.value = ''
  sourceUrl.value = ''
  translation.value = ''
  step.value = 'input'
}

function onStartExam(data) {
  questions.value = data.questions
  step.value = 'quiz'
}

function onSubmitted(data) {
  result.value = data
  step.value = 'result'
}

function restart() {
  summary.value = ''
  articleText.value = ''
  sourceUrl.value = ''
  translation.value = ''
  questions.value = []
  result.value = null
  step.value = 'input'
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f0f2f5;
  color: #333;
  min-height: 100vh;
}

.app {
  max-width: 720px;
  margin: 0 auto;
  padding: 20px 16px;
}

.header {
  text-align: center;
  padding: 32px 0 24px;
}

.header h1 {
  font-size: 28px;
  color: #1a1a2e;
  margin-bottom: 8px;
}

.subtitle {
  font-size: 14px;
  color: #888;
}

.main {
  min-height: 400px;
}
</style>
