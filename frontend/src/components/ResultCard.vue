<template>
  <el-card class="result-card" shadow="hover">
    <div class="card-top">
      <div class="card-title">{{ match.job_name }}</div>
      <div class="card-score">
        <el-progress
          type="circle"
          :width="52"
          :percentage="similarityPercent"
          :color="progressColor"
          :stroke-width="5"
        >
          <template #default>
            <span class="score-text">{{ similarityPercent }}%</span>
          </template>
        </el-progress>
      </div>
    </div>

    <div class="tag-row">
      <el-tag
        v-for="(tag, i) in summaryTags"
        :key="i"
        :type="tagTypes[i] || ''"
        size="default"
        class="info-tag"
      >
        {{ tag }}
      </el-tag>
    </div>

    <div class="content-section">
      <p class="jd-text" :class="{ expanded }">{{ match.content }}</p>
      <el-button link type="primary" @click="expanded = !expanded">
        {{ expanded ? '收起' : '展开全文' }}
        <el-icon><ArrowUp v-if="expanded" /><ArrowDown v-else /></el-icon>
      </el-button>
    </div>
  </el-card>
</template>

<script setup>
import { computed, ref } from 'vue'
import { ArrowDown, ArrowUp } from '@element-plus/icons-vue'

const props = defineProps({ match: Object })
const expanded = ref(false)

const similarityPercent = computed(() =>
  (props.match.similarity * 100).toFixed(1)
)

const progressColor = computed(() => {
  const pct = props.match.similarity * 100
  if (pct >= 85) return '#67c23a'
  if (pct >= 75) return '#409eff'
  return '#e6a23c'
})

const summaryTags = computed(() => {
  const fields = props.match.job_summary.split(' | ')
  // 顺序: job_title, company, location, salary, experience, education, category
  const labels = ['', '', '', '薪资', '', '', '']
  return fields.filter((_, i) => i !== 0 && i !== 1).map(f => f.trim()).filter(Boolean)
})

const tagTypes = ['', 'success', 'warning', '', 'info']
</script>

<style scoped>
.result-card {
  margin-bottom: 16px;
  border-radius: 10px;
}
.result-card :deep(.el-card__body) {
  padding: 20px 24px;
}
.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}
.card-title {
  font-size: 17px;
  font-weight: 600;
  color: #1a1a2e;
}
.score-text {
  font-size: 13px;
  font-weight: 600;
}
.tag-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}
.info-tag {
  border-radius: 6px;
}
.content-section {
  background: #f8f9fb;
  padding: 14px 16px;
  border-radius: 8px;
  border-left: 3px solid #4f8ff7;
}
.jd-text {
  font-size: 14px;
  color: #444;
  line-height: 1.8;
  margin: 0 0 8px 0;
  max-height: 60px;
  overflow: hidden;
  transition: max-height 0.3s ease;
}
.jd-text.expanded {
  max-height: 1000px;
}
</style>
