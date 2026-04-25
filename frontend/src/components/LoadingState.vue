<template>
  <div class="loading-state">
    <el-icon class="spinner" :size="40" color="#4f8ff7"><Loading /></el-icon>
    <p class="loading-text">正在分析简历并匹配岗位...</p>
    <p class="loading-hint">首次请求可能需要较长时间加载模型</p>
  </div>
</template>

<script setup>
import { Loading } from '@element-plus/icons-vue'
</script>

<style scoped>
.loading-state {
  text-align: center;
  padding: 60px 20px;
}
.spinner {
  animation: spin 1s linear infinite;
}
@keyframes spin {
  to { transform: rotate(360deg); }
}
.loading-text {
  margin-top: 16px;
  font-size: 16px;
  color: #333;
}
.loading-hint {
  margin-top: 8px;
  font-size: 13px;
  color: #999;
}
</style>
