<template>
  <section class="hero">
    <h1 class="hero-title">找到最适合你的岗位</h1>
    <p class="hero-desc">上传简历，AI 为你智能匹配最相关的岗位机会</p>
    <div class="hero-features">
      <div class="feature">
        <el-icon :size="24"><Document /></el-icon>
        <span>支持 TXT / PDF</span>
      </div>
      <div class="feature">
        <el-icon :size="24"><MagicStick /></el-icon>
        <span>语义智能匹配</span>
      </div>
      <div class="feature">
        <el-icon :size="24"><TrendCharts /></el-icon>
        <span>相似度评分</span>
      </div>
    </div>
  </section>
</template>

<script setup>
import { Document, MagicStick, TrendCharts } from '@element-plus/icons-vue'
</script>

<style scoped>
.hero {
  text-align: center;
  padding: 60px 20px 40px;
}
.hero-title {
  font-size: 32px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 12px;
}
.hero-desc {
  font-size: 16px;
  color: #666;
  margin-bottom: 32px;
}
.hero-features {
  display: flex;
  justify-content: center;
  gap: 40px;
}
.feature {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #4f8ff7;
  font-size: 15px;
  font-weight: 500;
}
</style>
