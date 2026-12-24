<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import type { Post } from '../types'
import { dateParts, excerpt, formatDate } from '../utils'

const posts = ref<Post[]>([])
const loading = ref(true)
const error = ref('')
const activeTag = ref('')

const tags = computed(() => {
  const seen = new Set<string>()
  for (const post of posts.value) {
    for (const tag of post.tags) seen.add(tag)
  }
  return [...seen]
})

const filteredPosts = computed(() =>
  activeTag.value ? posts.value.filter((post) => post.tags.includes(activeTag.value)) : posts.value,
)

onMounted(async () => {
  try {
    posts.value = await api.getPosts()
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
      <p class="eyebrow">DAILY NOTES</p>
      <h1>日常记录</h1>
      <p>把平凡的日子收集成时间线。一些碎碎念、一些小发现，都放在这里。</p>
    </header>

    <div v-if="tags.length" class="tag-bar">
      <button type="button" class="tag-btn" :class="{ active: activeTag === '' }" @click="activeTag = ''">
        全部
      </button>
      <button
        v-for="tag in tags"
        :key="tag"
        type="button"
        class="tag-btn"
        :class="{ active: activeTag === tag }"
        @click="activeTag = tag"
      >
        # {{ tag }}
      </button>
    </div>

    <p v-if="loading" class="state-note">正在翻找记录本…</p>
    <div v-else-if="error" class="alert error">{{ error }}</div>
    <EmptyState
      v-else-if="!posts.length"
      icon="✦"
      title="还没有日记"
      text="第一条记录正在酝酿中，稍后再来看看吧。"
    />
    <EmptyState
      v-else-if="!filteredPosts.length"
      icon="#"
      :title="`没有带「${activeTag}」标签的记录`"
      text="换一个标签看看吧。"
    />

    <div v-else class="timeline">
      <RouterLink
        v-for="(post, index) in filteredPosts"
        :key="post.id"
        :to="`/diary/${post.id}`"
        class="post-card card"
        :style="{ animationDelay: `${Math.min(index, 6) * 55}ms` }"
      >
        <div class="date-block" aria-hidden="true">
          <strong>{{ dateParts(post.entry_date).day }}</strong>
          <small>{{ dateParts(post.entry_date).monthYear }}</small>
        </div>
        <div v-if="post.cover_url" class="post-cover">
          <img :src="post.cover_url" :alt="post.title" loading="lazy" />
        </div>
        <div class="post-body">
          <div class="post-meta">
            <span class="pill pill-muted">{{ formatDate(post.entry_date) }}</span>
            <span v-if="post.mood" class="pill pill-pink">心情 · {{ post.mood }}</span>
          </div>
          <h2>{{ post.title }}</h2>
          <p class="post-excerpt">{{ excerpt(post.content, 150) || '（这篇记录没有正文）' }}</p>
          <div class="post-foot">
            <div class="post-tags">
              <span v-for="tag in post.tags" :key="tag" class="tag-text">#{{ tag }}</span>
            </div>
            <span class="read-more">阅读全文 →</span>
          </div>
        </div>
      </RouterLink>
    </div>
  </main>
</template>

<style scoped>
.tag-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 26px;
}

.tag-btn {
  border: 1.5px solid rgba(138, 107, 193, 0.18);
  background: rgba(255, 255, 255, 0.72);
  color: var(--purple-deep);
  border-radius: 999px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
}

.tag-btn:hover {
  border-color: rgba(138, 107, 193, 0.45);
  transform: translateY(-1px);
}

.tag-btn.active {
  background: var(--purple);
  border-color: var(--purple);
  color: #fff;
  box-shadow: 0 8px 18px rgba(138, 107, 193, 0.28);
}

.timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.post-card {
  display: flex;
  gap: 22px;
  padding: 22px 24px;
  align-items: stretch;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
  animation: rise-in 0.45s ease both;
}

.post-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.date-block {
  flex-shrink: 0;
  width: 78px;
  padding: 14px 8px;
  border-radius: 18px;
  background: linear-gradient(150deg, #f7eefc, #fde9ef);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  color: var(--purple-deep);
  align-self: flex-start;
}

.date-block strong {
  font-size: 30px;
  line-height: 1;
  font-weight: 900;
}

.date-block small {
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.04em;
  color: #9c86b8;
}

.post-cover {
  flex-shrink: 0;
  width: 150px;
  border-radius: 18px;
  overflow: hidden;
  background: #f7eefc;
  align-self: flex-start;
}

.post-cover img {
  width: 100%;
  height: 112px;
  object-fit: cover;
}

.post-body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.post-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-bottom: 10px;
}

.post-body h2 {
  font-size: 21px;
  line-height: 1.4;
  font-weight: 900;
  margin-bottom: 8px;
}

.post-excerpt {
  color: var(--ink-soft);
  font-size: 14.5px;
  line-height: 1.8;
  flex: 1;
}

.post-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 16px;
}

.post-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.tag-text {
  font-size: 12.5px;
  font-weight: 800;
  color: var(--purple);
}

.read-more {
  color: var(--purple-deep);
  font-weight: 900;
  font-size: 14px;
  margin-left: auto;
}

@media (max-width: 720px) {
  .post-card {
    flex-wrap: wrap;
    gap: 14px;
    padding: 18px;
  }

  .date-block {
    width: 62px;
    padding: 10px 6px;
  }

  .date-block strong {
    font-size: 24px;
  }

  .post-cover {
    width: 100%;
    order: 3;
  }

  .post-cover img {
    height: 160px;
  }

  .post-body {
    flex-basis: calc(100% - 80px);
  }
}
</style>
