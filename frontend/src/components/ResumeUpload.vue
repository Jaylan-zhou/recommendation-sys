<template>
  <div class="upload-wrapper">
    <el-upload
      ref="uploadRef"
      drag
      :auto-upload="false"
      accept=".txt,.pdf"
      :limit="1"
      :on-change="handleChange"
      :on-exceed="handleExceed"
      :on-remove="handleRemove"
    >
      <el-icon class="el-icon--upload" :size="48"><UploadFilled /></el-icon>
      <div class="el-upload__text">将简历拖到此处，或 <em>点击上传</em></div>
      <template #tip>
        <div class="el-upload__tip">支持 .txt 和 .pdf 格式，文件大小不超过 5MB</div>
      </template>
    </el-upload>
    <div class="submit-row">
      <el-button type="primary" size="large" :disabled="!selectedFile" :loading="loading" @click="handleSubmit">
        {{ loading ? '正在匹配中...' : '开始推荐' }}
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const emit = defineEmits(['submit'])
const props = defineProps({ loading: Boolean })

const selectedFile = ref(null)
const uploadRef = ref(null)

function handleChange(uploadFile) {
  const ext = uploadFile.name.slice(uploadFile.name.lastIndexOf('.')).toLowerCase()
  if (!['.txt', '.pdf'].includes(ext)) {
    ElMessage.error('仅支持 .txt 和 .pdf 格式')
    uploadRef.value.clearFiles()
    selectedFile.value = null
    return
  }
  if (uploadFile.size > 5 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过 5MB')
    uploadRef.value.clearFiles()
    selectedFile.value = null
    return
  }
  selectedFile.value = uploadFile.raw
}

function handleExceed() {
  ElMessage.warning('只能上传一个文件，请先移除已有文件')
}

function handleRemove() {
  selectedFile.value = null
}

function handleSubmit() {
  if (selectedFile.value) {
    emit('submit', selectedFile.value)
  }
}
</script>

<style scoped>
.upload-wrapper {
  max-width: 600px;
  margin: 0 auto;
  padding: 0 20px;
}
.submit-row {
  text-align: center;
  margin-top: 24px;
}
.submit-row .el-button {
  width: 200px;
  font-size: 16px;
  height: 44px;
}
</style>
