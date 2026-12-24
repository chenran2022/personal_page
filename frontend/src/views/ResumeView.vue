<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import EmptyState from '../components/EmptyState.vue'
import type { Profile, ResumeData, ResumeItem } from '../types'
import { externalUrl } from '../utils'

const profile = ref<Profile | null>(null)
const resume = ref<ResumeData | null>(null)
const loading = ref(true)
const error = ref('')

const experiences = computed(() => resume.value?.experience ?? [])
const projects = computed(() => resume.value?.project ?? [])
const education = computed(() => resume.value?.education ?? [])
const skills = computed(() => resume.value?.skill ?? [])

const hasAny = computed(
  () => experiences.value.length + projects.value.length + education.value.length + skills.value.length > 0,
)

const sections = computed(() => [
  { key: 'experience', icon: '✦', title: '工作经历', items: experiences.value },
  { key: 'project', icon: '◈', title: '项目经历', items: projects.value },
  { key: 'education', icon: '✎', title: '教育背景', items: education.value },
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

const displayName = computed(() => profile.value?.name?.trim() || '陈冉')
const tagline = computed(() => profile.value?.tagline?.trim() || '')
const resumeUrl = computed(() => profile.value?.resume_url?.trim() || '')
const resumeFileName = computed(() => `${displayName.value}-简历.pdf`)

function itemTags(item: ResumeItem): string[] {
  return item.tags ?? []
}

onMounted(async () => {
  const [profileResult, resumeResult] = await Promise.allSettled([api.getProfile(), api.getResume()])
  if (profileResult.status === 'fulfilled') profile.value = profileResult.value
  if (resumeResult.status === 'fulfilled') resume.value = resumeResult.value
  else error.value = resumeResult.reason instanceof Error ? resumeResult.reason.message : '加载失败，请稍后再试'
  loading.value = false
})
</script>

<template>
  <main class="page container">
    <header class="page-head">
      <p class="eyebrow">RESUME</p>
      <h1>面试简历</h1>
      <p>整理经历、技能与正在做的项目。也是一份不断更新的自我介绍。</p>
    </header>

    <div v-if="profile?.name?.trim() || tagline || contacts.length" class="identity card">
      <div class="identity-left">
        <strong>{{ displayName }}</strong>
        <span v-if="tagline">{{ tagline }}</span>
      </div>
      <div v-if="contacts.length" class="contact-list">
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
      </div>
    </div>

    <div v-if="resumeUrl" class="resume-doc card">
      <div class="doc-info">
        <span class="doc-badge" aria-hidden="true">PDF</span>
        <div>
          <strong>{{ displayName }} · 简历</strong>
          <span>在线预览或下载完整版 PDF 简历</span>
        </div>
      </div>
      <div class="doc-actions">
        <a :href="resumeUrl" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-sm">
          在线预览 ↗
        </a>
        <a :href="resumeUrl" :download="resumeFileName" class="btn btn-primary btn-sm">下载简历 ↓</a>
      </div>
    </div>

    <p v-if="loading" class="state-note">正在整理简历…</p>
    <div v-else-if="error" class="alert error">{{ error }}</div>
    <EmptyState
      v-else-if="!hasAny"
      icon="▣"
      :title="resumeUrl ? '详细版请看上方 PDF 简历' : '简历还在整理中'"
      :text="
        resumeUrl
          ? '经历、项目和技能条目还在整理中，完整内容可以先通过上方 PDF 查看。'
          : '经历、项目和技能马上就会更新到这里，稍后再来看看吧。'
      "
    />

    <div v-else class="resume-layout" :class="{ single: !skills.length }">
      <div class="resume-main">
        <template v-for="section in sections" :key="section.key">
          <section v-if="section.items.length" class="resume-section">
            <div class="sec-head">
              <span class="sec-icon" aria-hidden="true">{{ section.icon }}</span>
              <h2>{{ section.title }}</h2>
              <span class="sec-count">{{ section.items.length }}</span>
            </div>
            <div class="item-list">
              <article v-for="item in section.items" :key="item.id" class="item card">
                <div class="item-head">
                  <span v-if="item.period" class="period">{{ item.period }}</span>
                  <h3>{{ item.title }}</h3>
                  <p v-if="item.subtitle" class="subtitle">{{ item.subtitle }}</p>
                </div>
                <p v-if="item.description" class="desc">{{ item.description }}</p>
                <div v-if="itemTags(item).length || item.link" class="item-foot">
                  <div class="tags">
                    <span v-for="tag in itemTags(item)" :key="tag" class="pill"># {{ tag }}</span>
                  </div>
                  <a
                    v-if="item.link"
                    class="item-link"
                    :href="externalUrl(item.link)"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    查看详情 ↗
                  </a>
                </div>
              </article>
            </div>
          </section>
        </template>
      </div>

      <aside v-if="skills.length" class="skills card">
        <p class="eyebrow">SKILLS</p>
        <h2>技能清单</h2>
        <div class="skill-list">
          <div v-for="skill in skills" :key="skill.id" class="skill">
            <div class="skill-top">
              <strong>{{ skill.title }}</strong>
              <span v-if="skill.level !== null">{{ skill.level }}%</span>
            </div>
            <div v-if="skill.level !== null" class="skill-bar" role="presentation">
              <span :style="{ width: `${skill.level}%` }"></span>
            </div>
            <p v-if="skill.description" class="skill-desc">{{ skill.description }}</p>
            <div v-if="skill.tags.length" class="tags">
              <span v-for="tag in skill.tags" :key="tag" class="pill pill-muted"># {{ tag }}</span>
            </div>
          </div>
        </div>
      </aside>
    </div>
  </main>
</template>

<style scoped>
.identity {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  flex-wrap: wrap;
  padding: 20px 24px;
  margin-bottom: 30px;
  background: linear-gradient(120deg, #ffffff, #fbf4fd);
}

.identity-left {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.identity-left strong {
  font-size: 19px;
  font-weight: 900;
}

.identity-left span {
  font-size: 13.5px;
  color: var(--ink-soft);
}

.contact-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.contact-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 13px;
  border-radius: 999px;
  background: #f4ecfb;
  color: var(--purple-deep);
  font-size: 13px;
  font-weight: 800;
  word-break: break-all;
  transition: background 0.2s ease;
}

a.contact-chip:hover {
  background: #e9dcf7;
}

.resume-doc {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding: 20px 24px;
  margin-bottom: 30px;
  background: linear-gradient(120deg, #fff6fa, #f4ecfb);
}

.doc-info {
  display: flex;
  align-items: center;
  gap: 14px;
}

.doc-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  height: 52px;
  border-radius: 12px;
  background: linear-gradient(145deg, #f08b9d, #8a6bc1);
  color: #fff;
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.04em;
  flex-shrink: 0;
}

.doc-info div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.doc-info strong {
  font-size: 16px;
  font-weight: 900;
}

.doc-info span {
  font-size: 13px;
  color: var(--ink-soft);
}

.doc-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.contact-chip i {
  font-style: normal;
  color: var(--pink);
}

.resume-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(0, 0.82fr);
  gap: 26px;
  align-items: start;
}

.resume-layout.single {
  grid-template-columns: 1fr;
}

.resume-main {
  display: flex;
  flex-direction: column;
  gap: 34px;
  min-width: 0;
}

.sec-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}

.sec-icon {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  border-radius: 12px;
  background: #f4ecfb;
  color: var(--purple);
  font-size: 16px;
}

.sec-head h2 {
  font-size: 21px;
  font-weight: 900;
}

.sec-count {
  margin-left: auto;
  font-size: 12px;
  font-weight: 800;
  color: var(--ink-faint);
}

.item-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.item {
  padding: 20px 22px;
  border-left: 4px solid #e6d7f5;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.item:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-hover);
}

.item-head {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.period {
  font-size: 12px;
  font-weight: 900;
  color: var(--pink);
  letter-spacing: 0.03em;
}

.item h3 {
  font-size: 18.5px;
  font-weight: 900;
  line-height: 1.4;
}

.subtitle {
  font-size: 14px;
  font-weight: 700;
  color: var(--purple-deep);
}

.desc {
  margin-top: 12px;
  color: var(--ink-soft);
  font-size: 14.5px;
  line-height: 1.85;
  white-space: pre-line;
}

.item-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 14px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.item-link {
  color: var(--purple);
  font-size: 13.5px;
  font-weight: 900;
  white-space: nowrap;
}

.item-link:hover {
  text-decoration: underline;
}

.skills {
  padding: 26px 24px;
  position: sticky;
  top: 94px;
}

.skills h2 {
  margin: 8px 0 20px;
  font-size: 21px;
  font-weight: 900;
}

.skill-list {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.skill-top {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 8px;
}

.skill-top strong {
  font-size: 14.5px;
  font-weight: 900;
}

.skill-top span {
  font-size: 12.5px;
  font-weight: 900;
  color: var(--purple);
}

.skill-bar {
  height: 9px;
  border-radius: 999px;
  background: #f2eaf9;
  overflow: hidden;
}

.skill-bar span {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #f08b9d, #8a6bc1);
}

.skill-desc {
  margin-top: 8px;
  color: var(--ink-soft);
  font-size: 13px;
  line-height: 1.7;
}

.skill .tags {
  margin-top: 8px;
}

@media (max-width: 900px) {
  .resume-layout {
    grid-template-columns: 1fr;
  }

  .skills {
    position: static;
    order: -1;
  }
}
</style>
