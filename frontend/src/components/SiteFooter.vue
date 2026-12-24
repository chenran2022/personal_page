<script setup lang="ts">
const year = new Date().getFullYear()
</script>

<template>
  <footer class="site-footer">
    <div class="container footer-inner">
      <span>© {{ year }} PERSONAL ARCHIVE · Built with Vue &amp; FastAPI</span>
      <RouterLink to="/admin" class="footer-admin">✦ 内容管理</RouterLink>
    </div>
  </footer>
</template>
