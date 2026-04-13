<template>
  <div class="result-panel">
    <!-- 得分卡片 -->
    <div class="score-card">
      <div class="score-circle" :class="scoreClass">
        <span class="score-value">{{ result.score }}</span>
        <span class="score-total">/ {{ result.total }}</span>
      </div>
      <p class="score-label">{{ scoreLabel }}</p>
    </div>

    <!-- 逐题回顾 -->
    <div class="review-list">
      <div
        v-for="item in result.results"
        :key="item.index"
        class="review-item"
        :class="item.is_correct ? 'correct' : 'wrong'"
      >
        <div class="review-header">
          <span class="review-badge" :class="item.is_correct ? 'badge-correct' : 'badge-wrong'">
            {{ item.is_correct ? '正确' : '错误' }}
          </span>
          <span class="review-index">第 {{ item.index }} 题</span>
        </div>
        <p class="review-question">{{ item.question }}</p>
        <div class="review-answers">
          <span class="your-answer">
            你的答案: <strong>{{ item.your_answer }}</strong>
          </span>
          <span v-if="!item.is_correct" class="correct-answer">
            正确答案: <strong>{{ item.correct_answer }}</strong>
          </span>
        </div>
      </div>
    </div>

    <div class="actions">
      <button class="btn-primary" @click="$emit('restart')">
        重新开始
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  result: { type: Object, required: true }
})

defineEmits(['restart'])

const ratio = computed(() => props.result.score / props.result.total)

const scoreClass = computed(() => {
  if (ratio.value >= 0.8) return 'excellent'
  if (ratio.value >= 0.6) return 'good'
  return 'needs-improvement'
})

const scoreLabel = computed(() => {
  if (ratio.value >= 0.9) return '太棒了！掌握得非常好！'
  if (ratio.value >= 0.7) return '不错！继续加油！'
  if (ratio.value >= 0.5) return '还需努力，再看看文章吧'
  return '建议重新阅读文章，加深理解'
})
</script>

<style scoped>
.score-card {
  background: #fff;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;
}

.score-circle {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}

.score-circle.excellent {
  background: #f6ffed;
  border: 3px solid #52c41a;
}

.score-circle.good {
  background: #fffbe6;
  border: 3px solid #faad14;
}

.score-circle.needs-improvement {
  background: #fff2f0;
  border: 3px solid #ff4d4f;
}

.score-value {
  font-size: 40px;
  font-weight: bold;
  color: #1a1a2e;
  line-height: 1;
}

.score-total {
  font-size: 16px;
  color: #888;
}

.score-label {
  font-size: 16px;
  color: #666;
}

.review-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.review-item {
  background: #fff;
  border-radius: 10px;
  padding: 16px 20px;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
  border-left: 4px solid transparent;
}

.review-item.correct {
  border-left-color: #52c41a;
}

.review-item.wrong {
  border-left-color: #ff4d4f;
}

.review-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.review-badge {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.badge-correct {
  background: #f6ffed;
  color: #52c41a;
}

.badge-wrong {
  background: #fff2f0;
  color: #ff4d4f;
}

.review-index {
  font-size: 13px;
  color: #999;
}

.review-question {
  font-size: 14px;
  line-height: 1.6;
  color: #333;
  margin-bottom: 8px;
}

.review-answers {
  display: flex;
  gap: 16px;
  font-size: 13px;
}

.your-answer {
  color: #666;
}

.correct-answer {
  color: #ff4d4f;
}

.actions {
  text-align: center;
  margin-top: 24px;
}

.btn-primary {
  padding: 12px 32px;
  background: #4361ee;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #3a56d4;
}
</style>
