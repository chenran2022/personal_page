<script setup lang="ts">
import { nextTick, onMounted, reactive, ref } from 'vue'
import { api } from '../api'
import type { ResumeItem, ResumeItemPayload, ResumeKind } from '../types'
import { parseTags } from '../utils'

const kindLabels: Record<ResumeKind, string> = {
  experience: '工作经历',
  education: '教育背景',
  project: '项目经历',
  skill: '技能',
}

const kinds: ResumeKind[] = ['experience', 'project', 'education', 'skill']

function kindPill(kind: ResumeKind): string {
  return {
    experience: 'pill',
    education: 'pill-peach',
    project: 'pill-mint',
    skill: 'pill-sky',
  }[kind]
}

const items = ref<ResumeItem[]>([])
const loading = ref(true)
const error = ref('')
const notice = ref<{ type: 'success' | 'error'; text: string } | null>(null)
const saving = ref(false)
const showForm = ref(false)
const editingId = ref<number | null>(null)
const formEl = ref<HTMLFormElement | null>(null)

const form = reactive({
  kind: 'experience' as ResumeKind,
  title: '',
  subtitle: '',
  period: '',
  description: '',
  level: '',
  tags: '',
  link: '',
  sort_order: 0,
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    items.value = await api.adminListResume()
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载简历条目失败'
  } finally {
    loading.value = false
  }
}

function resetForm() {
  editingId.value = null
  form.kind = 'experience'
  form.title = ''
  form.subtitle = ''
  form.period = ''
  form.description = ''
  form.level = ''
  form.tags = ''
  form.link = ''
  form.sort_order = 0
  showForm.value = false
}

async function scrollToForm() {
  await nextTick()
  formEl.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function startCreate() {
  notice.value = null
  resetForm()
  showForm.value = true
  void scrollToForm()
}

function startEdit(item: ResumeItem) {
  notice.value = null
  editingId.value = item.id
  form.kind = item.kind
  form.title = item.title
  form.subtitle = item.subtitle
  form.period = item.period
  form.description = item.description
  form.level = item.level === null ? '' : String(item.level)
  form.tags = item.tags.join(', ')
  form.link = item.link
  form.sort_order = item.sort_order
  showForm.value = true
  void scrollToForm()
}

async function submit() {
  notice.value = null
  const title = form.title.trim()
  if (!title) {
    notice.value = { type: 'error', text: '请填写标题。' }
    return
  }

  let level: number | null = null
  const levelRaw = String(form.level ?? '').trim()
  if (form.kind === 'skill' && levelRaw !== '') {
    level = Number(levelRaw)
    if (!Number.isFinite(level) || level < 0 || level > 100) {
      notice.value = { type: 'error', text: '技能熟练度请填写 0–100 之间的数字，或留空表示不显示进度条。' }
      return
    }
  }

  const payload: ResumeItemPayload = {
    kind: form.kind,
    title,
    subtitle: form.subtitle.trim(),
    period: form.period.trim(),
    description: form.description,
    level,
    tags: parseTags(form.tags),
    link: form.link.trim(),
    sort_order: Number(form.sort_order) || 0,
  }

  saving.value = true
  try {
    if (editingId.value === null) {
      await api.createResumeItem(payload)
      notice.value = { type: 'success', text: '简历条目已添加。' }
    } else {
      await api.updateResumeItem(editingId.value, payload)
      notice.value = { type: 'success', text: '简历条目已更新。' }
    }
    resetForm()
    await load()
  } catch (e) {
    notice.value = { type: 'error', text: e instanceof Error ? e.message : '保存失败，请稍后再试' }
  } finally {
    saving.value = false
  }
}

async function remove(item: ResumeItem) {
  if (!window.confirm(`确定删除「${item.title}」吗？删除后无法恢复。`)) return
  notice.value = null
  try {
    await api.deleteResumeItem(item.id)
    if (editingId.value === item.id) resetForm()
    notice.value = { type: 'success', text: '简历条目已删除。' }
    await load()
  } catch (e) {
    notice.value = { type: 'error', text: e instanceof Error ? e.message : '删除失败，请稍后再试' }
  }
}

onMounted(load)
</script>

<template>
  <section class="admin-panel">
    <div class="panel-head">
      <div>
        <h2>面试简历</h2>
        <p>按类型添加工作经历、项目经历、教育背景和技能。数字越小的条目越靠前。</p>
      </div>
      <button type="button" class="btn btn-primary btn-sm" @click="startCreate">＋ 新增条目</button>
    </div>

    <div v-if="notice" class="alert" :class="notice.type">{{ notice.text }}</div>
    <div v-if="error" class="alert error">{{ error }}</div>

    <form v-if="showForm" ref="formEl" class="panel-card card form-grid" @submit.prevent="submit">
      <h3>{{ editingId === null ? '新增简历条目' : '编辑简历条目' }}</h3>

      <div class="form-row-3">
        <label class="field">
          <span>类型</span>
          <select v-model="form.kind">
            <option v-for="kind in kinds" :key="kind" :value="kind">{{ kindLabels[kind] }}</option>
          </select>
        </label>
        <label class="field">
          <span>排序（数字越小越靠前）</span>
          <input v-model.number="form.sort_order" type="number" min="-9999" max="9999" />
        </label>
        <label v-if="form.kind === 'skill'" class="field">
          <span>熟练度（0–100，可选）</span>
          <input v-model="form.level" type="number" min="0" max="100" placeholder="留空则不显示进度条" />
        </label>
      </div>

      <div class="form-row">
        <label class="field">
          <span>标题</span>
          <input
            v-model="form.title"
            type="text"
            maxlength="200"
            :placeholder="form.kind === 'skill' ? '例如：Python' : '例如：后端开发实习生'"
          />
        </label>
        <label class="field">
          <span>{{ form.kind === 'skill' ? '补充说明（可选）' : '机构 / 角色（可选）' }}</span>
          <input
            v-model="form.subtitle"
            type="text"
            maxlength="200"
            :placeholder="form.kind === 'skill' ? '例如：熟悉 FastAPI、SQLAlchemy' : form.kind === 'project' ? '例如：个人主页 · 全栈开发' : '例如：某某公司'"
          />
        </label>
      </div>

      <div class="form-row">
        <label class="field">
          <span>{{ form.kind === 'project' ? '时间（可选）' : '时间段（可选）' }}</span>
          <input v-model="form.period" type="text" maxlength="100" placeholder="例如：2024.06 – 2024.09" />
        </label>
        <label class="field">
          <span>链接（可选）</span>
          <input v-model="form.link" type="text" maxlength="500" placeholder="项目或作品链接" />
        </label>
      </div>

      <label class="field">
        <span>标签（可选）</span>
        <input v-model="form.tags" type="text" placeholder="Vue, FastAPI（用逗号分隔）" />
      </label>

      <label class="field">
        <span>描述（可选）</span>
        <textarea
          v-model="form.description"
          rows="4"
          maxlength="5000"
          placeholder="负责了什么、做成了什么、收获了什么。换行会保留。"
        ></textarea>
      </label>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? '保存中…' : editingId === null ? '添加条目' : '保存修改' }}
        </button>
        <button type="button" class="btn btn-ghost" :disabled="saving" @click="resetForm">取消</button>
      </div>
    </form>

    <p v-if="loading" class="state-note">正在加载简历条目…</p>

    <div v-else-if="!items.length" class="empty-state">
      <div class="empty-icon" aria-hidden="true">▣</div>
      <h3>简历还是空的</h3>
      <p>点击右上角的「新增条目」，先添加一段经历、一个项目或一项技能。</p>
    </div>

    <div v-else class="admin-list">
      <article v-for="item in items" :key="item.id" class="admin-list-item">
        <div class="item-main">
          <div class="item-title-row">
            <span class="pill" :class="kindPill(item.kind)">{{ kindLabels[item.kind] }}</span>
            <strong>{{ item.title }}</strong>
            <span v-if="item.level !== null" class="pill pill-muted">{{ item.level }}%</span>
          </div>
          <p class="item-sub">
            <template v-if="item.subtitle">{{ item.subtitle }} · </template>
            <template v-if="item.period">{{ item.period }} · </template>
            排序 {{ item.sort_order }}
            <template v-if="item.tags.length"> · {{ item.tags.map((t) => `#${t}`).join(' ') }}</template>
          </p>
        </div>
        <div class="item-actions">
          <button type="button" class="btn btn-ghost" @click="startEdit(item)">编辑</button>
          <button type="button" class="btn btn-danger" @click="remove(item)">删除</button>
        </div>
      </article>
    </div>
  </section>
</template>
