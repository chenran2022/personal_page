<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import type { Hobby } from '../types'
import { externalUrl } from '../utils'

const hobbies = ref<Hobby[]>([])
const loading = ref(true)
const error = ref('')

const tones = ['lavender', 'pink', 'peach', 'mint', 'sky']

function toneClass(index: number): string {
  return `tone-${tones[index % tones.length]}`
}

onMounted(async () => {
  try {
    hobbies.value = await api.getHobbies()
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
      <p class="eyebrow">INTERESTS</p>
      <h1>兴趣档案</h1>
      <p>音乐、游戏、动漫，还有那些让我眼睛发光的小事。</p>
    </header>

    <p v-if="loading" class="state-note">正在整理收藏夹…</p>
    <div v-else-if="error" class="alert error">{{ error }}</div>
    <EmptyState
      v-else-if="!hobbies.length"
      icon="♫"
      title="兴趣档案还空着"
      text="喜欢的音乐、游戏和角色，之后会慢慢收藏到这里。"
    />

    <template v-else>
      <div class="hobby-grid">
        <article
          v-for="(hobby, index) in hobbies"
          :key="hobby.id"
          class="hobby-card card"
          :class="toneClass(index)"
          :style="{ animationDelay: `${Math.min(index, 8) * 50}ms` }"
        >
          <div class="hobby-visual">
            <img v-if="hobby.image_url" :src="hobby.image_url" :alt="hobby.title" loading="lazy" />
            <span v-else class="hobby-emoji" aria-hidden="true">{{ hobby.emoji || '✦' }}</span>
          </div>
          <div class="hobby-body">
            <div class="hobby-top">
              <span v-if="hobby.category" class="pill hobby-pill">{{ hobby.category }}</span>
              <span class="hobby-index" aria-hidden="true">0{{ index + 1 }}</span>
            </div>
            <h2>{{ hobby.title }}</h2>
            <p v-if="hobby.description" class="hobby-desc">{{ hobby.description }}</p>
            <a
              v-if="hobby.link"
              class="hobby-link"
              :href="externalUrl(hobby.link)"
              target="_blank"
              rel="noopener noreferrer"
            >
              去看看 ↗
            </a>
          </div>
        </article>
      </div>

      <div class="hobby-note">
        <span aria-hidden="true">✿</span>
        <p>保持好奇，是给生活留的一扇窗。</p>
        <span aria-hidden="true">✿</span>
      </div>
    </template>
  </main>
</template>

<style scoped>
.hobby-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 22px;
}

.hobby-card {
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: transform 0.24s ease, box-shadow 0.24s ease;
  animation: rise-in 0.45s ease both;
  border-top: 4px solid var(--tone-accent, #cbb6e8);
}

.hobby-card:hover {
  transform: translateY(-6px) rotate(-0.6deg);
  box-shadow: var(--shadow-hover);
}

.tone-lavender {
  --tone-bg: linear-gradient(145deg, #f2e7fb, #e6d6f7);
  --tone-accent: #b79be0;
}

.tone-pink {
  --tone-bg: linear-gradient(145deg, #fde7ed, #f9d2dc);
  --tone-accent: #f0a3b4;
}

.tone-peach {
  --tone-bg: linear-gradient(145deg, #fff0e0, #ffe0c4);
  --tone-accent: #f2bd8b;
}

.tone-mint {
  --tone-bg: linear-gradient(145deg, #e4f5ec, #cdebd9);
  --tone-accent: #94d0b1;
}

.tone-sky {
  --tone-bg: linear-gradient(145deg, #e6f1ff, #cfe2fb);
  --tone-accent: #9dbfe9;
}

.hobby-visual {
  height: 170px;
  background: var(--tone-bg);
  display: grid;
  place-items: center;
  overflow: hidden;
}

.hobby-visual img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hobby-emoji {
  display: grid;
  place-items: center;
  width: 92px;
  height: 92px;
  border-radius: 34% 66% 58% 42% / 48% 44% 56% 52%;
  background: rgba(255, 255, 255, 0.58);
  font-size: 44px;
  line-height: 1;
  color: var(--purple-deep);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.7);
}

.hobby-body {
  padding: 20px 22px 22px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.hobby-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.hobby-pill {
  background: var(--tone-bg);
  color: var(--ink);
}

.hobby-index {
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.08em;
  color: var(--ink-faint);
}

.hobby-body h2 {
  font-size: 20px;
  font-weight: 900;
  line-height: 1.35;
  margin-bottom: 8px;
}

.hobby-desc {
  flex: 1;
  color: var(--ink-soft);
  font-size: 14px;
  line-height: 1.8;
  white-space: pre-line;
}

.hobby-link {
  display: inline-flex;
  align-self: flex-start;
  margin-top: 16px;
  color: var(--purple);
  font-size: 14px;
  font-weight: 900;
}

.hobby-link:hover {
  text-decoration: underline;
}

.hobby-note {
  margin-top: 46px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: var(--purple);
  font-size: 15px;
  font-weight: 800;
  text-align: center;
}

.hobby-note span {
  color: #e8afc0;
}

@media (max-width: 900px) {
  .hobby-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .hobby-grid {
    grid-template-columns: 1fr;
  }
}
</style>
