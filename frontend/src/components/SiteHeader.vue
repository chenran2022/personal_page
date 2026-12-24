<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()

const links = [
  { to: '/', label: '首页' },
  { to: '/diary', label: '日常记录' },
  { to: '/notes', label: '学习笔记' },
  { to: '/resume', label: '面试简历' },
  { to: '/hobbies', label: '兴趣档案' },
]

function isActive(path: string): boolean {
  if (path === '/') return route.path === '/'
  return route.path === path || route.path.startsWith(`${path}/`)
}
</script>

<template>
  <header class="site-header">
    <div class="container nav-inner">
      <RouterLink to="/" class="brand" aria-label="返回首页">
        <span class="brand-mark">✦</span>
        <span class="brand-text">
          <strong>CR / PERSONAL</strong>
          <small>MY LITTLE UNIVERSE</small>
        </span>
      </RouterLink>
      <nav class="nav-links" aria-label="主导航">
        <RouterLink
          v-for="link in links"
          :key="link.to"
          :to="link.to"
          class="nav-link"
          :class="{ 'is-active': isActive(link.to) }"
        >
          {{ link.label }}
        </RouterLink>
      </nav>
    </div>
  </header>
</template>
