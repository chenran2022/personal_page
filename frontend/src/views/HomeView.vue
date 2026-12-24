<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import MusicToggle from '../components/MusicToggle.vue'
import type { Hobby, NoteSummary, Post, Profile, ResumeData } from '../types'
import { externalUrl } from '../utils'

const profile = ref<Profile | null>(null)
const posts = ref<Post[]>([])
const resume = ref<ResumeData | null>(null)
const hobbies = ref<Hobby[]>([])
const notes = ref<NoteSummary[]>([])

const displayName = computed(() => profile.value?.name?.trim() || '陈冉')
const tagline = computed(() => profile.value?.tagline?.trim() || '记录生活，探索兴趣，持续创造。')
const bio = computed(
  () => profile.value?.bio?.trim() || '这里将展示你的个人介绍、日常记录和作品。',
)
const quote = computed(
  () => profile.value?.quote?.trim() || '每一次记录，都是给未来自己的小小礼物。',
)
const quoteAuthor = computed(() => profile.value?.quote_author?.trim() || '— personal archive')

const resumeCount = computed(() => {
  const data = resume.value
  if (!data) return 0
  return data.experience.length + data.education.length + data.project.length + data.skill.length
})

const exploreCards = computed(() => [
  {
    icon: '✦',
    kicker: 'DAILY NOTES',
    title: '日常记录',
    text: '把平凡的日子收集成时间线。',
    to: '/diary',
    meta: posts.value.length ? `${posts.value.length} 篇记录` : '等待第一篇',
    tone: 'lavender',
  },
  {
    icon: '▣',
    kicker: 'RESUME',
    title: '面试简历',
    text: '整理经历、技能与正在做的项目。',
    to: '/resume',
    meta: resumeCount.value ? `${resumeCount.value} 项内容` : '正在整理中',
    tone: 'pink',
  },
  {
    icon: '✎',
    kicker: 'STUDY NOTES',
    title: '学习笔记',
    text: '把学过的知识整理成可以回看的地图。',
    to: '/notes',
    meta: notes.value.length ? `${notes.value.length} 篇笔记` : '等待第一笔',
    tone: 'mint',
  },
  {
    icon: '♫',
    kicker: 'INTERESTS',
    title: '兴趣档案',
    text: '音乐、游戏、动漫和喜欢的角色。',
    to: '/hobbies',
    meta: hobbies.value.length ? `${hobbies.value.length} 个爱好` : '等待收藏',
    tone: 'peach',
  },
])

const contacts = computed(() => {
  const p = profile.value
  if (!p) return []
  const items: { icon: string; label: string; href?: string }[] = []
  if (p.location.trim()) items.push({ icon: '⌖', label: p.location.trim() })
  if (p.email.trim()) items.push({ icon: '✉', label: p.email.trim(), href: `mailto:${p.email.trim()}` })
  if (p.github_url.trim()) items.push({ icon: '⌘', label: 'GitHub', href: externalUrl(p.github_url) })
  return items
})

onMounted(async () => {
  const [profileResult, postsResult, resumeResult, hobbiesResult, notesResult] = await Promise.allSettled([
    api.getProfile(),
    api.getPosts(),
    api.getResume(),
    api.getHobbies(),
    api.getNotes(),
  ])
  if (profileResult.status === 'fulfilled') profile.value = profileResult.value
  if (postsResult.status === 'fulfilled') posts.value = postsResult.value
  if (resumeResult.status === 'fulfilled') resume.value = resumeResult.value
  if (hobbiesResult.status === 'fulfilled') hobbies.value = hobbiesResult.value
  if (notesResult.status === 'fulfilled') notes.value = notesResult.value
})
</script>

<template>
  <main class="page home container">
    <section class="hero">
      <div class="hero-copy">
        <p class="eyebrow">WELCOME TO MY LITTLE UNIVERSE</p>
        <h1>
          你好，我是<br />
          <span>{{ displayName }}</span>
          <i class="spark" aria-hidden="true">✨</i>
        </h1>
        <p class="tagline">{{ tagline }}</p>
        <p class="intro">{{ bio }}</p>
        <div class="hero-actions">
          <a href="#explore" class="btn btn-primary">认识一下 →</a>
          <RouterLink to="/resume" class="btn btn-ghost">看看简历</RouterLink>
        </div>
        <div class="hero-tags">
          <span class="pill pill-pink">✦ 持续更新中</span>
          <span class="pill pill-mint">♡ 日常收集者</span>
        </div>
      </div>

      <div class="hero-art" :class="{ 'is-empty': !profile?.avatar_url }" aria-hidden="true">
        <div class="blob-shadow"></div>
        <div class="avatar-blob">
          <img v-if="profile?.avatar_url" :src="profile.avatar_url" :alt="`${displayName} 的头像`" />
          <template v-else>
            <span class="blob-star">✦</span>
            <small>YOUR AVATAR</small>
          </template>
        </div>
        <div class="float-card">
          <span class="status-dot"></span>
          <div>
            <strong>今日份记录</strong>
            <small>{{ posts.length ? '生活正在被好好收藏' : '从第一篇开始吧' }}</small>
          </div>
        </div>
        <div class="float-chip">✦ 记录 · 探索 · 创造</div>
        <span class="deco deco-1">✿</span>
        <span class="deco deco-2">✧</span>
        <span class="deco deco-3">♡</span>
      </div>
    </section>

    <section id="explore" class="explore">
      <div class="section-head">
        <div>
          <p class="eyebrow">EXPLORE</p>
          <h2>这里有我的四个小角落</h2>
        </div>
        <p class="section-note">慢慢看，不着急。</p>
      </div>

      <div class="explore-grid">
        <RouterLink
          v-for="card in exploreCards"
          :key="card.title"
          :to="card.to"
          class="explore-card card"
          :class="`tone-${card.tone}`"
        >
          <div class="card-top">
            <span class="card-icon">{{ card.icon }}</span>
            <span class="card-kicker">{{ card.kicker }}</span>
          </div>
          <h3>{{ card.title }}</h3>
          <p class="card-text">{{ card.text }}</p>
          <div class="card-foot">
            <span class="pill pill-muted">{{ card.meta }}</span>
            <span class="go">进入页面 →</span>
          </div>
        </RouterLink>
      </div>
    </section>

    <section class="about card">
      <div class="about-copy">
        <p class="eyebrow">ABOUT ME</p>
        <h2>一点关于我的小事</h2>
        <p class="about-text">
          这里没有标准答案，只有一些正在发生的日常、认真整理过的经历，和让我眼睛发光的小爱好。
        </p>
        <div class="contact-list">
          <template v-if="contacts.length">
            <component
              :is="item.href ? 'a' : 'span'"
              v-for="item in contacts"
              :key="item.label"
              :href="item.href"
              :target="item.href && item.href.startsWith('http') ? '_blank' : undefined"
              :rel="item.href && item.href.startsWith('http') ? 'noopener noreferrer' : undefined"
              class="contact-chip"
            >
              <i aria-hidden="true">{{ item.icon }}</i>{{ item.label }}
            </component>
          </template>
          <span v-else class="pill pill-muted">联系方式待补充</span>
        </div>
      </div>

      <blockquote class="quote-card">
        <span class="quote-mark" aria-hidden="true">“</span>
        <p>{{ quote }}</p>
        <cite>{{ quoteAuthor }}</cite>
      </blockquote>
    </section>

    <MusicToggle />
  </main>
</template>

<style scoped>
.hero {
  display: grid;
  grid-template-columns: 1.08fr 0.92fr;
  align-items: center;
  gap: 44px;
  padding: 54px 0 72px;
  min-height: 560px;
}

.hero-copy {
  animation: rise-in 0.55s ease both;
}

.hero h1 {
  margin: 20px 0 18px;
  font-size: clamp(42px, 5.6vw, 66px);
  line-height: 1.12;
  letter-spacing: -0.02em;
  font-weight: 900;
}

.hero h1 span {
  color: var(--purple);
}

.spark {
  font-style: normal;
  display: inline-block;
  font-size: 0.72em;
  transform: translateY(-4px);
  animation: floaty 3.6s ease-in-out infinite;
}

.tagline {
  font-size: clamp(17px, 2vw, 21px);
  font-weight: 800;
  color: var(--ink);
  line-height: 1.55;
}

.intro {
  margin-top: 10px;
  max-width: 520px;
  font-size: 15.5px;
  line-height: 1.85;
  color: var(--ink-soft);
  white-space: pre-line;
}

.hero-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 26px;
}

.hero-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 22px;
}

.hero-art {
  position: relative;
  display: grid;
  place-items: center;
  min-height: 400px;
}

.blob-shadow {
  position: absolute;
  width: 300px;
  height: 300px;
  top: 50%;
  left: 50%;
  border-radius: 46% 54% 60% 40% / 48% 42% 58% 52%;
  background: var(--purple-soft);
  transform: translate(-38%, -42%) rotate(8deg);
}

.avatar-blob {
  position: relative;
  z-index: 1;
  width: 300px;
  height: 300px;
  border-radius: 42% 58% 63% 37% / 45% 42% 58% 55%;
  background: linear-gradient(140deg, #f8c9d3 0%, #f2b8c8 48%, #dcbfe9 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  color: #fff;
  overflow: hidden;
  box-shadow: 0 24px 46px rgba(138, 107, 193, 0.22);
  animation: floaty 6s ease-in-out infinite;
}

.avatar-blob img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.blob-star {
  font-size: 84px;
  line-height: 1;
  text-shadow: 0 8px 20px rgba(168, 84, 114, 0.22);
}

.avatar-blob small {
  font-size: 11px;
  letter-spacing: 0.24em;
  font-weight: 800;
  color: rgba(255, 255, 255, 0.92);
}

.float-card {
  position: absolute;
  z-index: 2;
  left: 0;
  bottom: 26px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 14px 32px rgba(93, 68, 123, 0.14);
  backdrop-filter: blur(6px);
}

.float-card strong {
  display: block;
  font-size: 13px;
  line-height: 1.3;
}

.float-card small {
  display: block;
  font-size: 11.5px;
  color: var(--ink-soft);
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #7ac59b;
  box-shadow: 0 0 0 4px rgba(122, 197, 155, 0.22);
  flex-shrink: 0;
}

.float-chip {
  position: absolute;
  z-index: 2;
  right: -4px;
  top: 36px;
  padding: 9px 15px;
  border-radius: 999px;
  background: #fff;
  color: var(--purple-deep);
  font-size: 12.5px;
  font-weight: 800;
  box-shadow: 0 10px 26px rgba(93, 68, 123, 0.12);
}

.deco {
  position: absolute;
  color: var(--pink);
  font-size: 22px;
  z-index: 0;
}

.deco-1 {
  top: 6px;
  left: 34px;
  color: #e6b3c1;
  font-size: 28px;
  animation: floaty 5s ease-in-out infinite;
}

.deco-2 {
  bottom: 60px;
  right: 28px;
  color: var(--purple);
  animation: floaty 4.2s ease-in-out 0.6s infinite;
}

.deco-3 {
  bottom: 4px;
  left: 46%;
  color: #f0a3b2;
  font-size: 20px;
}

.explore {
  padding: 18px 0 12px;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 22px;
}

.section-head h2,
.about-copy h2 {
  margin-top: 8px;
  font-size: clamp(25px, 3.2vw, 34px);
  line-height: 1.25;
  font-weight: 900;
}

.section-note {
  color: var(--ink-faint);
  font-size: 14px;
  font-weight: 700;
  padding-bottom: 6px;
}

.explore-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
}

.explore-card {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 26px 24px 22px;
  overflow: hidden;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.explore-card::after {
  content: '';
  position: absolute;
  right: -36px;
  top: -36px;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  opacity: 0.55;
  transition: transform 0.3s ease;
}

.explore-card.tone-lavender::after {
  background: #f0e3fb;
}

.explore-card.tone-pink::after {
  background: #fde1e8;
}

.explore-card.tone-peach::after {
  background: #ffe9d4;
}

.explore-card.tone-mint::after {
  background: #d9f1e4;
}

.explore-card:hover {
  transform: translateY(-6px);
  box-shadow: var(--shadow-hover);
}

.explore-card:hover::after {
  transform: scale(1.18);
}

.card-top {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.card-icon {
  display: grid;
  place-items: center;
  width: 50px;
  height: 50px;
  border-radius: 17px;
  font-size: 24px;
  color: var(--purple);
  background: #f4ecfb;
}

.tone-pink .card-icon {
  color: #d96c84;
  background: #fde9ee;
}

.tone-peach .card-icon {
  color: #c9803f;
  background: #fff0e0;
}

.tone-mint .card-icon {
  color: #2f7d5b;
  background: #e3f5ec;
}

.card-kicker {
  font-size: 10.5px;
  font-weight: 900;
  letter-spacing: 0.16em;
  color: var(--ink-faint);
}

.explore-card h3 {
  position: relative;
  z-index: 1;
  font-size: 22px;
  font-weight: 900;
  margin-bottom: 8px;
}

.card-text {
  position: relative;
  z-index: 1;
  color: var(--ink-soft);
  font-size: 14.5px;
  line-height: 1.75;
  flex: 1;
}

.card-foot {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 22px;
  flex-wrap: wrap;
}

.go {
  color: var(--purple);
  font-weight: 900;
  font-size: 14px;
}

.about {
  margin-top: 56px;
  padding: 38px;
  display: grid;
  grid-template-columns: 1.05fr 0.95fr;
  gap: 34px;
  align-items: center;
  background:
    linear-gradient(120deg, rgba(255, 255, 255, 0.96), rgba(253, 246, 251, 0.96));
}

.about-text {
  margin-top: 14px;
  color: var(--ink-soft);
  font-size: 15px;
  line-height: 1.85;
  max-width: 480px;
}

.contact-list {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
  margin-top: 20px;
}

.contact-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 8px 14px;
  border-radius: 999px;
  background: #f6f0fb;
  color: var(--purple-deep);
  font-size: 13px;
  font-weight: 800;
  transition: background 0.2s ease;
  word-break: break-all;
}

a.contact-chip:hover {
  background: #ebe0f8;
}

.contact-chip i {
  font-style: normal;
  color: var(--pink);
}

.quote-card {
  position: relative;
  margin: 0;
  padding: 32px 30px 26px;
  border-radius: 24px;
  background: linear-gradient(145deg, #f6ecfb, #fde9ef);
  color: var(--purple-deep);
}

.quote-mark {
  position: absolute;
  top: 8px;
  left: 20px;
  font-size: 62px;
  font-family: Georgia, serif;
  line-height: 1;
  color: rgba(138, 107, 193, 0.24);
}

.quote-card p {
  position: relative;
  font-size: clamp(18px, 2.1vw, 22px);
  font-weight: 800;
  line-height: 1.65;
  text-align: center;
  padding-top: 12px;
}

.quote-card cite {
  display: block;
  margin-top: 14px;
  text-align: center;
  font-style: normal;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #a18bb9;
}

@media (max-width: 1080px) {
  .explore-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 920px) {
  .hero {
    grid-template-columns: 1fr;
    gap: 30px;
    padding: 40px 0 52px;
    min-height: auto;
  }

  .hero-art {
    min-height: 340px;
    order: -1;
  }

  .avatar-blob,
  .blob-shadow {
    width: 240px;
    height: 240px;
  }

  .blob-star {
    font-size: 66px;
  }

  .float-card {
    left: max(0px, calc(50% - 210px));
    bottom: 8px;
  }

  .float-chip {
    right: max(0px, calc(50% - 210px));
    top: 8px;
  }

  .explore-grid {
    grid-template-columns: 1fr;
  }

  .about {
    grid-template-columns: 1fr;
    padding: 28px;
  }

  .section-note {
    display: none;
  }
}

@media (max-width: 520px) {
  .hero-art {
    min-height: 300px;
  }

  .avatar-blob,
  .blob-shadow {
    width: 210px;
    height: 210px;
  }

  .float-card {
    padding: 10px 12px;
    left: 0;
  }

  .float-chip {
    right: 0;
    font-size: 11.5px;
    padding: 7px 12px;
  }

  .hero-actions .btn {
    padding: 12px 20px;
  }
}
</style>
