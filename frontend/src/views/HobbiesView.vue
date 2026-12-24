<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import type { Hobby } from '../types'
import { externalUrl } from '../utils'

interface HobbyGroup extends Hobby {
  children: Hobby[]
  tone: string
}

const hobbies = ref<Hobby[]>([])
const loading = ref(true)
const error = ref('')

const tones = ['lavender', 'pink', 'peach', 'mint', 'sky']

// 接口返回扁平列表，这里按 parent_id 组装成「一级分类 -> 子卡片」两层结构
const groups = computed<HobbyGroup[]>(() => {
  const roots = hobbies.value.filter((hobby) => hobby.parent_id === null)
  const rootIds = new Set(roots.map((root) => root.id))
  const childrenByParent = new Map<number, Hobby[]>()

  for (const hobby of hobbies.value) {
    if (hobby.parent_id === null) continue
    const list = childrenByParent.get(hobby.parent_id) ?? []
    list.push(hobby)
    childrenByParent.set(hobby.parent_id, list)
  }

  const result: HobbyGroup[] = roots.map((root, index) => ({
    ...root,
    children: childrenByParent.get(root.id) ?? [],
    tone: `tone-${tones[index % tones.length]}`,
  }))

  // 兜底：如果父卡片被删掉了，孤立子卡片也单独展示，避免内容凭空消失
  const orphans = hobbies.value.filter(
    (hobby) => hobby.parent_id !== null && !rootIds.has(hobby.parent_id),
  )
  for (const orphan of orphans) {
    result.push({
      ...orphan,
      parent_id: null,
      children: [],
      tone: `tone-${tones[result.length % tones.length]}`,
    })
  }
  return result
})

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
      v-else-if="!groups.length"
      icon="♫"
      title="兴趣档案还空着"
      text="喜欢的音乐、游戏和角色，之后会慢慢收藏到这里。"
    />

    <template v-else>
      <div class="hobby-groups">
        <section
          v-for="(group, index) in groups"
          :key="group.id"
          class="hobby-group card"
          :class="group.tone"
          :style="{ animationDelay: `${Math.min(index, 6) * 70}ms` }"
        >
          <div class="group-head">
            <div class="group-visual">
              <img v-if="group.image_url" :src="group.image_url" :alt="group.title" loading="lazy" />
              <span v-else class="group-emoji" aria-hidden="true">{{ group.emoji || '✦' }}</span>
            </div>
            <div class="group-copy">
              <div class="group-top">
                <span v-if="group.category" class="pill hobby-pill">{{ group.category }}</span>
                <span class="group-index" aria-hidden="true">0{{ index + 1 }}</span>
              </div>
              <h2>{{ group.title }}</h2>
              <p v-if="group.description" class="group-desc">{{ group.description }}</p>
              <p v-else-if="!group.children.length" class="group-desc is-placeholder">
                内容正在慢慢补充中…
              </p>
              <a
                v-if="group.link"
                class="hobby-link"
                :href="externalUrl(group.link)"
                target="_blank"
                rel="noopener noreferrer"
              >
                去看看 ↗
              </a>
            </div>
          </div>

          <div v-if="group.children.length" class="sub-grid">
            <article
              v-for="(child, childIndex) in group.children"
              :key="child.id"
              class="sub-card"
              :style="{ animationDelay: `${Math.min(childIndex, 8) * 45}ms` }"
            >
              <div class="sub-visual">
                <img v-if="child.image_url" :src="child.image_url" :alt="child.title" loading="lazy" />
                <span v-else class="sub-emoji" aria-hidden="true">{{ child.emoji || '✦' }}</span>
              </div>
              <div class="sub-body">
                <span v-if="child.category" class="pill sub-pill">{{ child.category }}</span>
                <h3>{{ child.title }}</h3>
                <p v-if="child.description" class="sub-desc">{{ child.description }}</p>
              </div>
              <a
                v-if="child.link"
                class="sub-link"
                :href="externalUrl(child.link)"
                target="_blank"
                rel="noopener noreferrer"
                :aria-label="`去看看 ${child.title}`"
              >
                ↗
              </a>
            </article>
          </div>
        </section>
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
.hobby-groups {
  display: flex;
  flex-direction: column;
  gap: 26px;
}

.hobby-group {
  position: relative;
  overflow: hidden;
  padding: 28px;
  border-top: 4px solid var(--tone-accent, #cbb6e8);
  background:
    linear-gradient(140deg, rgba(255, 255, 255, 0.96), rgba(255, 253, 251, 0.9));
  animation: rise-in 0.45s ease both;
}

.hobby-group::before {
  content: '';
  position: absolute;
  right: -70px;
  top: -70px;
  width: 210px;
  height: 210px;
  border-radius: 50%;
  background: var(--tone-bg);
  opacity: 0.55;
  pointer-events: none;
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

.group-head {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 24px;
}

.group-visual {
  width: 112px;
  height: 112px;
  flex-shrink: 0;
  border-radius: 32px;
  background: var(--tone-bg);
  display: grid;
  place-items: center;
  overflow: hidden;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.7);
}

.group-visual img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.group-emoji {
  font-size: 52px;
  line-height: 1;
}

.group-copy {
  min-width: 0;
  flex: 1;
}

.group-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 6px;
}

.hobby-pill {
  background: var(--tone-soft);
  color: var(--purple-deep);
}

.group-index {
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.08em;
  color: var(--ink-faint);
}

.group-copy h2 {
  font-size: clamp(22px, 2.6vw, 28px);
  font-weight: 900;
  line-height: 1.3;
}

.group-desc {
  margin-top: 6px;
  color: var(--ink-soft);
  font-size: 14.5px;
  line-height: 1.8;
  white-space: pre-line;
}

.group-desc.is-placeholder {
  color: var(--ink-faint);
}

.hobby-link {
  display: inline-flex;
  margin-top: 8px;
  color: var(--purple);
  font-size: 14px;
  font-weight: 900;
}

.hobby-link:hover {
  text-decoration: underline;
}

.sub-grid {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-top: 24px;
  padding-top: 22px;
  border-top: 1.5px dashed var(--line);
}

.sub-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.9);
  border: 1.5px solid rgba(239, 228, 239, 0.9);
  transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
  animation: rise-in 0.4s ease both;
}

.sub-card:hover {
  transform: translateY(-4px);
  border-color: var(--tone-accent);
  box-shadow: 0 14px 30px rgba(93, 68, 123, 0.12);
}

.sub-visual {
  width: 52px;
  height: 52px;
  flex-shrink: 0;
  border-radius: 17px;
  background: var(--tone-bg);
  display: grid;
  place-items: center;
  overflow: hidden;
}

.sub-visual img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.sub-emoji {
  font-size: 25px;
  line-height: 1;
}

.sub-body {
  min-width: 0;
  flex: 1;
}

.sub-pill {
  margin-bottom: 4px;
  padding: 2px 9px;
  font-size: 10.5px;
  background: var(--tone-soft);
  color: var(--purple-deep);
}

.sub-body h3 {
  font-size: 16.5px;
  font-weight: 900;
  line-height: 1.35;
  word-break: break-word;
}

.sub-desc {
  margin-top: 4px;
  color: var(--ink-soft);
  font-size: 12.5px;
  line-height: 1.65;
  white-space: pre-line;
}

.sub-link {
  align-self: flex-start;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--tone-soft);
  color: var(--purple-deep);
  font-size: 13px;
  font-weight: 900;
  transition: transform 0.2s ease;
}

.sub-link:hover {
  transform: translate(2px, -2px);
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
  .sub-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .hobby-group {
    padding: 20px;
  }

  .group-head {
    gap: 16px;
    align-items: flex-start;
  }

  .group-visual {
    width: 78px;
    height: 78px;
    border-radius: 24px;
  }

  .group-emoji {
    font-size: 38px;
  }

  .sub-grid {
    gap: 12px;
    margin-top: 18px;
    padding-top: 18px;
  }

  .sub-card {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
    padding: 14px;
  }

  .sub-visual {
    width: 44px;
    height: 44px;
    border-radius: 15px;
  }

  .sub-emoji {
    font-size: 21px;
  }

  .sub-link {
    position: absolute;
    top: 12px;
    right: 12px;
  }
}

@media (max-width: 380px) {
  .sub-grid {
    grid-template-columns: 1fr;
  }
}
</style>
