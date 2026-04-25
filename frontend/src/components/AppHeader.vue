<template>
  <header class="app-header">
    <div class="header-content">
      <span class="logo">SmartHire</span>
      <span class="subtitle">基于 RAG 的岗位智能推荐系统</span>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  background: linear-gradient(135deg, #4f8ff7 0%, #2d6ce0 100%);
  color: #fff;
  padding: 0 24px;
  height: 60px;
  display: flex;
  align-items: center;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
.header-content {
  max-width: 960px;
  width: 100%;
  margin: 0 auto;
  display: flex;
  align-items: baseline;
  gap: 12px;
}
.logo {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.5px;
}
.subtitle {
  font-size: 14px;
  opacity: 0.8;
}
</style>
