<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import type { NoteSummary } from '../types'
import { formatDate } from '../utils'

const notes = ref<NoteSummary[]>([])
const loading = ref(true)
const error = ref('')
const activeCategory = ref('')
const keyword = ref('')

const categories = computed(() => {
  const counter = new Map<string, number>()
  for (const note of notes.value) {
    const key = note.category || '未分类'
    counter.set(key, (counter.get(key) ?? 0) + 1)
  }
  return [...counter.entries()]
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'zh-CN'))
    .map(([name, count]) => ({ name, count }))
})

const filteredNotes = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  return notes.value.filter((note) => {
    const category = note.category || '未分类'
    if (activeCategory.value && category !== activeCategory.value) return false
    if (!q) return true
    const haystack = [note.title, note.summary, note.category, ...note.tags].join(' ').toLowerCase()
    return haystack.includes(q)
  })
})

function hasAttachment(note: NoteSummary): boolean {
  return Boolean(note.attachment_url)
}

onMounted(async () => {
  try {
    notes.value = await api.getNotes()
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载失败，请稍后再试'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main class="page container">
    <header class="page-head">
      <p class="eyebrow">STUDY NOTES</p>
      <h1>学习笔记</h1>
      <p>把学过的知识整理成可以回看的地图：编程语言、框架、工具，还有一些踩过的坑。</p>
    </header>

    <div v-if="notes.length" class="notes-toolbar">
      <div class="category-bar" role="tablist" aria-label="笔记分类">
        <button
          type="button"
          class="category-btn"
          :class="{ active: activeCategory === '' }"
          @click="activeCategory = ''"
        >
          全部 <small>{{ notes.length }}</small>
        </button>
        <button
          v-for="item in categories"
          :key="item.name"
          type="button"
          class="category-btn"
          :class="{ active: activeCategory === item.name }"
          @click="activeCategory = item.name"
        >
          {{ item.name }} <small>{{ item.count }}</small>
        </button>
      </div>
      <label class="search-box">
        <span aria-hidden="true">⌕</span>
        <input v-model="keyword" type="search" placeholder="搜索标题、摘要或标签" aria-label="搜索笔记" />
      </label>
    </div>

    <p v-if="loading" class="state-note">正在翻开笔记本…</p>
    <div v-else-if="error" class="alert error">{{ error }}</div>
    <EmptyState
      v-else-if="!notes.length"
      icon="✎"
      title="还没有学习笔记"
      text="整理好的笔记会慢慢出现在这里，稍后再来看看吧。"
    />
    <EmptyState
      v-else-if="!filteredNotes.length"
      icon="⌕"
      title="没有找到对应的笔记"
      text="换一个分类或关键词试试看。"
    />

    <div v-else class="notes-grid">
      <RouterLink
        v-for="(note, index) in filteredNotes"
        :key="note.id"
        :to="`/notes/${note.id}`"
        class="note-card card"
        :style="{ animationDelay: `${Math.min(index, 8) * 45}ms` }"
      >
        <div class="note-top">
          <span class="pill pill-category">{{ note.category || '未分类' }}</span>
          <span class="note-date">{{ formatDate(note.updated_at) }}</span>
        </div>
        <h2>{{ note.title }}</h2>
        <p class="note-summary">{{ note.summary || '这篇笔记还没有写摘要，点进去看看吧。' }}</p>
        <div class="note-foot">
          <div class="note-tags">
            <span v-for="tag in note.tags" :key="tag" class="tag-text">#{{ tag }}</span>
            <span v-if="hasAttachment(note)" class="pill pill-muted">含附件</span>
          </div>
          <span class="read-more">开始阅读 →</span>
        </div>
      </RouterLink>
    </div>
  </main>
</template>

<style scoped>
.notes-toolbar {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 24px;
}

.category-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.category-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1.5px solid rgba(138, 107, 193, 0.18);
  background: rgba(255, 255, 255, 0.72);
  color: var(--purple-deep);
  border-radius: 999px;
  padding: 8px 15px;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
}

.category-btn small {
  font-size: 11px;
  font-weight: 800;
  opacity: 0.7;
}

.category-btn:hover {
  border-color: rgba(138, 107, 193, 0.45);
  transform: translateY(-1px);
}

.category-btn.active {
  background: var(--purple);
  border-color: var(--purple);
  color: #fff;
  box-shadow: 0 8px 18px rgba(138, 107, 193, 0.28);
}

.search-box {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  border-radius: 999px;
  background: var(--surface);
  border: 1.5px solid rgba(138, 107, 193, 0.16);
  box-shadow: var(--shadow);
  color: var(--ink-faint);
  font-size: 15px;
  flex-shrink: 0;
}

.search-box input {
  border: 0;
  outline: none;
  background: transparent;
  font: inherit;
  font-size: 13.5px;
  color: var(--ink);
  width: 170px;
}

.search-box input::placeholder {
  color: var(--ink-faint);
}

.notes-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.note-card {
  display: flex;
  flex-direction: column;
  padding: 24px 24px 20px;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
  animation: rise-in 0.4s ease both;
}

.note-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.note-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}

.pill-category {
  background: #f1e7fb;
  color: var(--purple-deep);
  max-width: 70%;
  overflow: hidden;
  text-overflow: ellipsis;
}

.note-date {
  font-size: 12px;
  font-weight: 800;
  color: var(--ink-faint);
  white-space: nowrap;
}

.note-card h2 {
  font-size: 20px;
  line-height: 1.4;
  font-weight: 900;
  margin-bottom: 8px;
  color: var(--ink);
}

.note-summary {
  flex: 1;
  color: var(--ink-soft);
  font-size: 14px;
  line-height: 1.8;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.note-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 16px;
}

.note-tags {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.tag-text {
  font-size: 12px;
  font-weight: 800;
  color: var(--purple);
}

.read-more {
  margin-left: auto;
  color: var(--purple-deep);
  font-weight: 900;
  font-size: 13.5px;
}

@media (max-width: 860px) {
  .notes-grid {
    grid-template-columns: 1fr;
  }

  .search-box {
    width: 100%;
  }

  .search-box input {
    width: 100%;
  }
}
</style>
