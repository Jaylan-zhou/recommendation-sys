<template>
  <div class="app-container">
    <AppHeader />
    <main class="main-content">
      <HeroSection />
      <ResumeUpload :loading="loading" @submit="handleSubmit" />
      <LoadingState v-if="loading" />
      <ResultList v-if="results.length > 0" :matches="results" :query-preview="queryPreview" />
    </main>
    <footer class="app-footer">
      <p>基于 RAG 的个性化招聘岗位智能推荐系统 · 毕业设计</p>
    </footer>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import AppHeader from './components/AppHeader.vue'
import HeroSection from './components/HeroSection.vue'
import ResumeUpload from './components/ResumeUpload.vue'
import LoadingState from './components/LoadingState.vue'
import ResultList from './components/ResultList.vue'
import { recommend } from './api/recommend.js'

const loading = ref(false)
const results = ref([])
const queryPreview = ref('')

async function handleSubmit(file) {
  loading.value = true
  results.value = []
  queryPreview.value = ''
  try {
    const { data } = await recommend(file)
    results.value = data.matches
    queryPreview.value = data.query_preview
  } catch (err) {
    const msg = err.response?.data?.detail || '推荐请求失败，请重试'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
body {
  font-family: -apple-system, "PingFang SC", "Helvetica Neue", Arial, sans-serif;
  background: #f5f7fa;
  color: #333;
  min-height: 100vh;
}
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.main-content {
  flex: 1;
}
.app-footer {
  text-align: center;
  padding: 20px;
  color: #aaa;
  font-size: 13px;
  border-top: 1px solid #eee;
  background: #fff;
}
</style>
