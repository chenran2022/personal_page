<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import { api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import type { NoteSummary } from '../types'
import { formatDate } from '../utils'

interface NoteGroupDef {
  key: string
  title: string
  icon: string
  desc: string
  tone: string
  categories: string[]
}

interface NoteGroup extends NoteGroupDef {
  notes: NoteSummary[]
  preview: NoteSummary[]
}

// 把后台里的细分类（Python、FastAPI、LeetCode……）归到几张主题卡片里。
// 没写进这里的新分类也不会丢，会自动落到最后的「其他资料」卡片。
const GROUP_DEFS: NoteGroupDef[] = [
  {
    key: 'lang',
    title: '编程语言',
    icon: '🐍',
    desc: 'Python、C++ 的语法基础、异步编程与练习题',
    tone: 'tone-lavender',
    categories: ['Python', 'C++'],
  },
  {
    key: 'backend',
    title: '后端开发',
    icon: '🧩',
    desc: 'FastAPI 入门、课程课件与项目实战',
    tone: 'tone-mint',
    categories: ['FastAPI'],
  },
  {
    key: 'frontend',
    title: '前端开发',
    icon: '🎨',
    desc: 'React 19、TypeScript 与 Next.js 学习笔记',
    tone: 'tone-sky',
    categories: ['React', 'Next.js'],
  },
  {
    key: 'algo',
    title: '算法刷题',
    icon: '🧠',
    desc: 'LeetCode 刷题心得与电子书笔记',
    tone: 'tone-peach',
    categories: ['LeetCode'],
  },
  {
    key: 'ai',
    title: 'AI 与大模型',
    icon: '🤖',
    desc: 'LangChain、LangGraph、Codex、Milvus 与 AI 视频',
    tone: 'tone-pink',
    categories: ['实习准备', 'AI 工具', 'AI 视频'],
  },
  {
    key: 'vision',
    title: '视觉与硬件',
    icon: '👁️',
    desc: 'OpenCV、RoboMaster 视觉调试与硬件基础',
    tone: 'tone-grape',
    categories: ['OpenCV 视觉'],
  },
  {
    key: 'tools',
    title: '开发工具',
    icon: '🛠️',
    desc: 'Conda、Typora、Blender 等工具使用笔记',
    tone: 'tone-lemon',
    categories: ['开发工具', 'Blender', '其他'],
  },
]

const notes = ref<NoteSummary[]>([])
const loading = ref(true)
const error = ref('')
const activeGroup = ref('')
const keyword = ref('')
const notesSection = ref<HTMLElement | null>(null)

const groups = computed<NoteGroup[]>(() => {
  const known = new Set<string>()
  const result: NoteGroup[] = []

  for (const def of GROUP_DEFS) {
    def.categories.forEach((category) => known.add(category))
    const list = notes.value.filter((note) => def.categories.includes(note.category || '未分类'))
    if (!list.length) continue
    result.push({ ...def, notes: list, preview: list.slice(0, 3) })
  }

  const rest = notes.value.filter((note) => !known.has(note.category || '未分类'))
  if (rest.length) {
    result.push({
      key: 'other',
      title: '其他资料',
      icon: '📚',
      desc: '还没归类的笔记与资料',
      tone: 'tone-lemon',
      categories: [],
      notes: rest,
      preview: rest.slice(0, 3),
    })
  }
  return result
})

const activeGroupName = computed(() => {
  if (!activeGroup.value) return ''
  return groups.value.find((group) => group.key === activeGroup.value)?.title ?? ''
})

const headingTitle = computed(() => {
  const q = keyword.value.trim()
  if (q) return `搜索「${q}」`
  return activeGroupName.value || '全部笔记'
})

const filteredNotes = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  // 输入关键词时在所有笔记里搜；否则按选中的分类卡片筛选
  if (q) {
    return notes.value.filter((note) => {
      const haystack = [note.title, note.summary, note.category, ...note.tags].join(' ').toLowerCase()
      return haystack.includes(q)
    })
  }
  if (!activeGroup.value) return notes.value
  return groups.value.find((group) => group.key === activeGroup.value)?.notes ?? []
})

function hasAttachment(note: NoteSummary): boolean {
  return Boolean(note.attachment_url)
}

async function selectGroup(key: string) {
  keyword.value = ''
  activeGroup.value = activeGroup.value === key ? '' : key
  await nextTick()
  notesSection.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function resetFilters() {
  activeGroup.value = ''
  keyword.value = ''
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

    <p v-if="loading" class="state-note">正在翻开笔记本…</p>
    <div v-else-if="error" class="alert error">{{ error }}</div>
    <EmptyState
      v-else-if="!notes.length"
      icon="✎"
      title="还没有学习笔记"
      text="整理好的笔记会慢慢出现在这里，稍后再来看看吧。"
    />

    <template v-else>
      <!-- 分类卡片：每张卡片代表一个学习主题，卡片里放着该主题下的笔记 -->
      <section class="groups-section" aria-label="笔记分类">
        <div class="section-head">
          <div>
            <p class="eyebrow">CATEGORIES</p>
            <h2>笔记分类</h2>
          </div>
          <label class="search-box">
            <span aria-hidden="true">⌕</span>
            <input v-model="keyword" type="search" placeholder="搜索标题、摘要或标签" aria-label="搜索笔记" />
          </label>
        </div>

        <div class="group-grid">
          <article
            v-for="(group, index) in groups"
            :key="group.key"
            class="group-card card"
            :class="[group.tone, { active: activeGroup === group.key }]"
            role="button"
            tabindex="0"
            :aria-pressed="activeGroup === group.key"
            :style="{ animationDelay: `${Math.min(index, 6) * 55}ms` }"
            @click="selectGroup(group.key)"
            @keydown.enter.prevent="selectGroup(group.key)"
            @keydown.space.prevent="selectGroup(group.key)"
          >
            <div class="group-top">
              <span class="group-icon" aria-hidden="true">{{ group.icon }}</span>
              <span class="group-count">{{ group.notes.length }} 篇</span>
            </div>
            <h3>{{ group.title }}</h3>
            <p class="group-desc">{{ group.desc }}</p>
            <ul class="group-preview">
              <li v-for="note in group.preview" :key="note.id">
                <RouterLink :to="`/notes/${note.id}`" @click.stop>
                  <span class="preview-dot" aria-hidden="true"></span>
                  <span class="preview-title">{{ note.title }}</span>
                </RouterLink>
              </li>
            </ul>
            <div class="group-foot">
              <span v-if="group.notes.length > group.preview.length" class="group-more-rest">
                还有 {{ group.notes.length - group.preview.length }} 篇
              </span>
              <span class="group-more">
                {{ activeGroup === group.key ? '正在查看' : `查看 ${group.notes.length} 篇` }} →
              </span>
            </div>
          </article>
        </div>
      </section>

      <!-- 笔记列表：根据上面的分类卡片或搜索关键词筛选 -->
      <section ref="notesSection" class="notes-section" aria-label="笔记列表">
        <div class="notes-head">
          <div>
            <p class="eyebrow">NOTES</p>
            <h2>
              {{ headingTitle }}
              <small>{{ filteredNotes.length }} 篇</small>
            </h2>
          </div>
          <button
            v-if="activeGroup || keyword"
            type="button"
            class="clear-btn"
            @click="resetFilters"
          >
            查看全部
          </button>
        </div>

        <EmptyState
          v-if="!filteredNotes.length"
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
      </section>
    </template>
  </main>
</template>

<style scoped>
/* ---------- 分类卡片 ---------- */
.groups-section {
  margin-bottom: 40px;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}

.section-head h2 {
  font-size: clamp(22px, 2.6vw, 28px);
  font-weight: 900;
  line-height: 1.25;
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
  width: 180px;
}

.search-box input::placeholder {
  color: var(--ink-faint);
}

.group-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.group-card {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 22px 22px 18px;
  overflow: hidden;
  cursor: pointer;
  border-top: 4px solid var(--tone-accent, #cbb6e8);
  background: linear-gradient(140deg, rgba(255, 255, 255, 0.96), rgba(255, 253, 251, 0.9));
  transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
  animation: rise-in 0.42s ease both;
  outline: none;
}

.group-card::before {
  content: '';
  position: absolute;
  right: -58px;
  top: -58px;
  width: 170px;
  height: 170px;
  border-radius: 50%;
  background: var(--tone-bg);
  opacity: 0.55;
  pointer-events: none;
  transition: transform 0.3s ease;
}

.group-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.group-card:hover::before {
  transform: scale(1.08);
}

.group-card:focus-visible {
  box-shadow: 0 0 0 3px var(--tone-accent), var(--shadow-hover);
}

.group-card.active {
  border-color: var(--tone-accent);
  border-top-color: var(--tone-accent);
  box-shadow: 0 0 0 2px var(--tone-accent), var(--shadow-hover);
}

.tone-lavender {
  --tone-bg: linear-gradient(145deg, #f2e7fb, #e6d6f7);
  --tone-soft: #f4ecfb;
  --tone-accent: #b79be0;
}

.tone-pink {
  --tone-bg: linear-gradient(145deg, #fde7ed, #f9d2dc);
  --tone-soft: #fdeef2;
  --tone-accent: #f0a3b4;
}

.tone-peach {
  --tone-bg: linear-gradient(145deg, #fff0e0, #ffe0c4);
  --tone-soft: #fff3e6;
  --tone-accent: #f2bd8b;
}

.tone-mint {
  --tone-bg: linear-gradient(145deg, #e4f5ec, #cdebd9);
  --tone-soft: #e9f7f0;
  --tone-accent: #94d0b1;
}

.tone-sky {
  --tone-bg: linear-gradient(145deg, #e6f1ff, #cfe2fb);
  --tone-soft: #edf4ff;
  --tone-accent: #9dbfe9;
}

.tone-grape {
  --tone-bg: linear-gradient(145deg, #ece6ff, #d8cdfb);
  --tone-soft: #f0ecff;
  --tone-accent: #a892e8;
}

.tone-lemon {
  --tone-bg: linear-gradient(145deg, #fff7dd, #ffeab8);
  --tone-soft: #fff8e4;
  --tone-accent: #e8c465;
}

.group-top {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 14px;
}

.group-icon {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  border-radius: 18px;
  background: var(--tone-bg);
  font-size: 26px;
  line-height: 1;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.7);
}

.group-count {
  display: inline-flex;
  align-items: center;
  padding: 4px 11px;
  border-radius: 999px;
  background: var(--tone-soft);
  color: var(--purple-deep);
  font-size: 12px;
  font-weight: 900;
}

.group-card h3 {
  position: relative;
  z-index: 1;
  font-size: 20px;
  font-weight: 900;
  line-height: 1.35;
  margin-bottom: 6px;
}

.group-desc {
  position: relative;
  z-index: 1;
  color: var(--ink-soft);
  font-size: 13px;
  line-height: 1.75;
  min-height: 2.6em;
}

.group-preview {
  position: relative;
  z-index: 1;
  list-style: none;
  margin: 14px 0 0;
  padding: 12px 0 0;
  border-top: 1.5px dashed var(--line);
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex: 1;
}

.group-preview li {
  min-width: 0;
}

.group-preview a {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 5px 8px;
  margin: 0 -8px;
  border-radius: 10px;
  color: var(--ink);
  font-size: 13.5px;
  font-weight: 700;
  transition: background 0.18s ease, color 0.18s ease;
}

.group-preview a:hover {
  background: var(--tone-soft);
  color: var(--purple-deep);
}

.preview-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--tone-accent);
  flex-shrink: 0;
}

.preview-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.group-foot {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid rgba(239, 228, 239, 0.75);
  font-size: 12.5px;
  font-weight: 800;
}

.group-more-rest {
  color: var(--ink-faint);
}

.group-more {
  margin-left: auto;
  color: var(--purple-deep);
  font-weight: 900;
}

/* ---------- 笔记列表 ---------- */
.notes-section {
  scroll-margin-top: 96px;
  padding-top: 8px;
}

.notes-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.notes-head h2 {
  display: flex;
  align-items: baseline;
  gap: 10px;
  font-size: clamp(22px, 2.6vw, 28px);
  font-weight: 900;
  line-height: 1.25;
}

.notes-head h2 small {
  font-size: 13px;
  font-weight: 800;
  color: var(--ink-faint);
}

.clear-btn {
  border: 1.5px solid rgba(138, 107, 193, 0.22);
  background: rgba(255, 255, 255, 0.8);
  color: var(--purple-deep);
  border-radius: 999px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease, border-color 0.2s ease;
}

.clear-btn:hover {
  background: var(--purple);
  border-color: var(--purple);
  color: #fff;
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

@media (max-width: 1040px) {
  .group-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 860px) {
  .notes-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .group-grid {
    grid-template-columns: 1fr;
  }

  .section-head {
    align-items: flex-start;
  }

  .search-box {
    width: 100%;
  }

  .search-box input {
    width: 100%;
  }
}
</style>
