<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ApiError, api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import type { Post } from '../types'
import { formatDate } from '../utils'

const route = useRoute()
const post = ref<Post | null>(null)
const loading = ref(true)
const error = ref('')

async function load(id: string) {
  loading.value = true
  error.value = ''
  post.value = null
  try {
    post.value = await api.getPost(Number(id))
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) {
      error.value = '这篇记录不存在，或者还没有公开。'
    } else {
      error.value = e instanceof Error ? e.message : '加载失败，请稍后再试'
    }
  } finally {
    loading.value = false
  }
}

watch(
  () => route.params.id,
  (id) => {
    if (typeof id === 'string' && id) void load(id)
  },
  { immediate: true },
)
</script>

<template>
  <main class="page container detail-page">
    <RouterLink to="/diary" class="back-link">← 返回日常记录</RouterLink>

    <p v-if="loading" class="state-note">正在打开这一页…</p>

    <EmptyState v-else-if="error" icon="✎" title="打不开这篇记录" :text="error">
      <RouterLink to="/diary" class="btn btn-ghost btn-sm">回到记录列表</RouterLink>
    </EmptyState>

    <article v-else-if="post" class="detail-card card">
      <div class="detail-meta">
        <span class="pill pill-muted">{{ formatDate(post.entry_date) }}</span>
        <span v-if="post.mood" class="pill pill-pink">心情 · {{ post.mood }}</span>
      </div>
      <h1>{{ post.title }}</h1>
      <div v-if="post.tags.length" class="detail-tags">
        <span v-for="tag in post.tags" :key="tag" class="pill"># {{ tag }}</span>
      </div>
      <img v-if="post.cover_url" class="detail-cover" :src="post.cover_url" :alt="post.title" />
      <div class="detail-content">{{ post.content || '（这篇记录没有正文）' }}</div>
      <div class="detail-foot">
        <RouterLink to="/diary" class="btn btn-ghost btn-sm">← 看看其他记录</RouterLink>
      </div>
    </article>
  </main>
</template>

<style scoped>
.detail-page {
  padding-top: 34px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  font-size: 14px;
  font-weight: 800;
  color: var(--purple-deep);
  margin-bottom: 20px;
  padding: 7px 13px;
  border-radius: 999px;
  background: rgba(138, 107, 193, 0.08);
  transition: background 0.2s ease;
}

.back-link:hover {
  background: rgba(138, 107, 193, 0.17);
}

.detail-card {
  padding: clamp(24px, 4vw, 46px);
  max-width: 860px;
  margin: 0 auto;
  animation: rise-in 0.4s ease both;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}

.detail-card h1 {
  font-size: clamp(28px, 4.4vw, 40px);
  line-height: 1.3;
  font-weight: 900;
  letter-spacing: -0.01em;
}

.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 14px;
}

.detail-cover {
  width: 100%;
  max-height: 420px;
  object-fit: cover;
  border-radius: 20px;
  margin-top: 24px;
  background: #f7eefc;
}

.detail-content {
  margin-top: 28px;
  padding-top: 26px;
  border-top: 1px dashed rgba(138, 107, 193, 0.22);
  font-size: 16.5px;
  line-height: 2;
  color: var(--ink);
  white-space: pre-wrap;
  word-break: break-word;
}

.detail-foot {
  margin-top: 34px;
  display: flex;
  justify-content: flex-start;
}
</style>
