<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ApiError, api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import { renderMarkdown } from '../markdown'
import type { Note } from '../types'
import { formatDate } from '../utils'

const route = useRoute()
const note = ref<Note | null>(null)
const loading = ref(true)
const error = ref('')

const html = computed(() => (note.value ? renderMarkdown(note.value.content) : ''))

const isPdf = computed(() => /\.pdf($|[?#])/i.test(note.value?.attachment_url || ''))

const attachmentType = computed(() => {
  const url = note.value?.attachment_url || ''
  const match = url.split(/[?#]/)[0].match(/\.([a-z0-9]+)$/i)
  return match ? match[1].toUpperCase() : '文件'
})

async function load(id: string) {
  loading.value = true
  error.value = ''
  note.value = null
  try {
    note.value = await api.getNote(Number(id))
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) {
      error.value = '这篇笔记不存在，或者还没有公开。'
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
    <RouterLink to="/notes" class="back-link">← 返回学习笔记</RouterLink>

    <p v-if="loading" class="state-note">正在翻开笔记…</p>

    <EmptyState v-else-if="error" icon="✎" title="打不开这篇笔记" :text="error">
      <RouterLink to="/notes" class="btn btn-ghost btn-sm">回到笔记列表</RouterLink>
    </EmptyState>

    <article v-else-if="note" class="detail-card card">
      <div class="detail-meta">
        <span class="pill pill-category">{{ note.category || '未分类' }}</span>
        <span class="pill pill-muted">更新于 {{ formatDate(note.updated_at) }}</span>
        <span v-if="note.attachment_url" class="pill pill-pink">含附件</span>
      </div>
      <h1>{{ note.title }}</h1>
      <p v-if="note.summary" class="detail-summary">{{ note.summary }}</p>
      <div v-if="note.tags.length" class="detail-tags">
        <span v-for="tag in note.tags" :key="tag" class="pill"># {{ tag }}</span>
      </div>

      <div v-if="note.attachment_url" class="attachment-card">
        <div class="attachment-icon" aria-hidden="true">{{ attachmentType }}</div>
        <div class="attachment-info">
          <strong>{{ note.attachment_name || '附件资料' }}</strong>
          <small>{{ attachmentType }} 文档{{ isPdf ? ' · 支持在线预览' : ' · 点击下载查看' }}</small>
        </div>
        <div class="attachment-actions">
          <a
            v-if="isPdf"
            :href="note.attachment_url"
            target="_blank"
            rel="noopener noreferrer"
            class="btn btn-ghost btn-sm"
          >
            在线预览 ↗
          </a>
          <a :href="note.attachment_url" :download="note.attachment_name || undefined" class="btn btn-primary btn-sm">
            下载附件
          </a>
        </div>
      </div>

      <div v-if="note.content" class="markdown-body" v-html="html"></div>

      <div class="detail-foot">
        <RouterLink to="/notes" class="btn btn-ghost btn-sm">← 看看其他笔记</RouterLink>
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
  max-width: 900px;
  margin: 0 auto;
  animation: rise-in 0.4s ease both;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}

.pill-category {
  background: #f1e7fb;
  color: var(--purple-deep);
}

.detail-card h1 {
  font-size: clamp(28px, 4.4vw, 40px);
  line-height: 1.3;
  font-weight: 900;
  letter-spacing: -0.01em;
}

.detail-summary {
  margin-top: 12px;
  color: var(--ink-soft);
  font-size: 15.5px;
  line-height: 1.8;
}

.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 14px;
}

.attachment-card {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
  margin-top: 24px;
  padding: 16px 18px;
  border-radius: 20px;
  background: linear-gradient(135deg, #f8f1fc, #fdeef2);
  border: 1px solid rgba(138, 107, 193, 0.15);
}

.attachment-icon {
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
  border-radius: 15px;
  background: #fff;
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 0.03em;
  color: var(--purple-deep);
  flex-shrink: 0;
  box-shadow: 0 8px 18px rgba(93, 68, 123, 0.1);
}

.attachment-info {
  flex: 1;
  min-width: 160px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.attachment-info strong {
  font-size: 15px;
  color: var(--ink);
  word-break: break-all;
}

.attachment-info small {
  font-size: 12.5px;
  color: var(--ink-soft);
}

.attachment-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.detail-foot {
  margin-top: 34px;
  display: flex;
  justify-content: flex-start;
}

@media (max-width: 620px) {
  .detail-card {
    padding: 22px 18px;
  }

  .attachment-actions {
    width: 100%;
  }

  .attachment-actions .btn {
    flex: 1;
  }
}
</style>
