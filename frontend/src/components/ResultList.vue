<template>
  <div class="result-list">
    <div class="result-header">
      <h2>为您推荐 <span class="highlight">{{ matches.length }}</span> 个岗位</h2>
      <p class="query-preview">{{ queryPreview }}...</p>
    </div>
    <ResultCard v-for="(m, i) in matches" :key="i" :match="m" />
  </div>
</template>

<script setup>
import ResultCard from './ResultCard.vue'

defineProps({
  matches: Array,
  queryPreview: String,
})
</script>

<style scoped>
.result-list {
  max-width: 760px;
  margin: 0 auto;
  padding: 0 20px 40px;
}
.result-header {
  margin-bottom: 20px;
}
.result-header h2 {
  font-size: 20px;
  color: #1a1a2e;
  margin-bottom: 8px;
}
.highlight {
  color: #4f8ff7;
}
.query-preview {
  font-size: 13px;
  color: #888;
  background: #f5f7fa;
  padding: 8px 12px;
  border-radius: 6px;
  line-height: 1.6;
}
</style>
