<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { api } from '../api'
import { renderMarkdown } from '../markdown'
import type { Note } from '../types'
import { excerpt, formatDate, parseTags } from '../utils'

const notes = ref<Note[]>([])
const loading = ref(true)
const error = ref('')
const notice = ref<{ type: 'success' | 'error'; text: string } | null>(null)
const saving = ref(false)
const uploading = ref(false)
const showForm = ref(false)
const showPreview = ref(false)
const editingId = ref<number | null>(null)
const formEl = ref<HTMLFormElement | null>(null)

const form = reactive({
  title: '',
  category: '',
  summary: '',
  content: '',
  tags: '',
  attachment_url: '',
  attachment_name: '',
  sort_order: 0,
  is_published: true,
})

const previewHtml = computed(() => renderMarkdown(form.content))

async function load() {
  loading.value = true
  error.value = ''
  try {
    notes.value = await api.adminListNotes()
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载笔记失败'
  } finally {
    loading.value = false
  }
}

function resetForm() {
  editingId.value = null
  form.title = ''
  form.category = ''
  form.summary = ''
  form.content = ''
  form.tags = ''
  form.attachment_url = ''
  form.attachment_name = ''
  form.sort_order = 0
  form.is_published = true
  showPreview.value = false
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

function startEdit(note: Note) {
  notice.value = null
  editingId.value = note.id
  form.title = note.title
  form.category = note.category
  form.summary = note.summary
  form.content = note.content
  form.tags = note.tags.join(', ')
  form.attachment_url = note.attachment_url
  form.attachment_name = note.attachment_name
  form.sort_order = note.sort_order
  form.is_published = note.is_published
  showPreview.value = false
  showForm.value = true
  void scrollToForm()
}

async function submit() {
  notice.value = null
  const title = form.title.trim()
  if (!title) {
    notice.value = { type: 'error', text: '请先填写笔记标题。' }
    return
  }
  if (!form.content.trim() && !form.attachment_url.trim()) {
    notice.value = { type: 'error', text: '正文和附件至少填一个。' }
    return
  }
  saving.value = true
  try {
    const payload = {
      title,
      category: form.category.trim(),
      summary: form.summary.trim(),
      content: form.content,
      tags: parseTags(form.tags),
      attachment_url: form.attachment_url.trim(),
      attachment_name: form.attachment_name.trim(),
      sort_order: Number(form.sort_order) || 0,
      is_published: form.is_published,
    }
    if (editingId.value === null) {
      await api.createNote(payload)
      notice.value = { type: 'success', text: form.is_published ? '笔记已发布。' : '笔记已保存为草稿。' }
    } else {
      await api.updateNote(editingId.value, payload)
      notice.value = { type: 'success', text: '笔记已更新。' }
    }
    resetForm()
    await load()
  } catch (e) {
    notice.value = { type: 'error', text: e instanceof Error ? e.message : '保存失败，请稍后再试' }
  } finally {
    saving.value = false
  }
}

async function remove(note: Note) {
  if (!window.confirm(`确定删除《${note.title}》吗？删除后无法恢复。`)) return
  notice.value = null
  try {
    await api.deleteNote(note.id)
    if (editingId.value === note.id) resetForm()
    notice.value = { type: 'success', text: '笔记已删除。' }
    await load()
  } catch (e) {
    notice.value = { type: 'error', text: e instanceof Error ? e.message : '删除失败，请稍后再试' }
  }
}

async function onAttachmentChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  notice.value = null
  uploading.value = true
  try {
    const result = await api.uploadFile(file)
    form.attachment_url = result.url
    form.attachment_name = file.name
    notice.value = { type: 'success', text: `附件已上传：${file.name}` }
  } catch (e) {
    notice.value = { type: 'error', text: e instanceof Error ? e.message : '附件上传失败' }
  } finally {
    uploading.value = false
  }
}

onMounted(load)
</script>

<template>
  <section class="admin-panel">
    <div class="panel-head">
      <div>
        <h2>学习笔记</h2>
        <p>用 Markdown 记录学习内容，支持代码块、表格和图片。取消勾选「立即公开」就只保存在后台。</p>
      </div>
      <button type="button" class="btn btn-primary btn-sm" @click="startCreate">＋ 新建笔记</button>
    </div>

    <div v-if="notice" class="alert" :class="notice.type">{{ notice.text }}</div>
    <div v-if="error" class="alert error">{{ error }}</div>

    <form v-if="showForm" ref="formEl" class="panel-card card form-grid" @submit.prevent="submit">
      <h3>{{ editingId === null ? '新建学习笔记' : '编辑学习笔记' }}</h3>

      <label class="field">
        <span>标题</span>
        <input v-model="form.title" type="text" maxlength="200" placeholder="例如：FastAPI 从入门到实战" />
      </label>

      <div class="form-row-3">
        <label class="field">
          <span>分类</span>
          <input v-model="form.category" type="text" maxlength="60" placeholder="例如：Python、FastAPI" />
        </label>
        <label class="field">
          <span>标签</span>
          <input v-model="form.tags" type="text" placeholder="后端, 学习（逗号分隔）" />
        </label>
        <label class="field">
          <span>排序权重</span>
          <input v-model.number="form.sort_order" type="number" min="-9999" max="9999" />
        </label>
      </div>

      <label class="field">
        <span>摘要（列表页展示）</span>
        <textarea v-model="form.summary" rows="2" maxlength="300" placeholder="一两句话说明这篇笔记讲了什么"></textarea>
      </label>

      <div class="note-editor-head">
        <span class="editor-label">正文（Markdown）</span>
        <button type="button" class="btn btn-ghost btn-sm" @click="showPreview = !showPreview">
          {{ showPreview ? '回到编辑' : '预览效果' }}
        </button>
      </div>

      <textarea
        v-if="!showPreview"
        v-model="form.content"
        class="markdown-input"
        rows="18"
        placeholder="支持 Markdown：## 标题、**加粗**、```代码块```、表格、图片等"
      ></textarea>
      <div v-else class="markdown-body preview-body" v-html="previewHtml"></div>

      <div class="attachment-editor">
        <div class="attachment-editor-head">
          <span class="editor-label">附件（可选，支持 PDF 或图片）</span>
          <label class="btn btn-ghost btn-sm upload-btn">
            {{ uploading ? '上传中…' : '上传附件' }}
            <input type="file" accept="application/pdf,image/*" hidden :disabled="uploading" @change="onAttachmentChange" />
          </label>
        </div>
        <div class="form-row">
          <label class="field">
            <span>附件地址</span>
            <input v-model="form.attachment_url" type="text" maxlength="500" placeholder="/uploads/xxxx.pdf 或外部链接" />
          </label>
          <label class="field">
            <span>附件显示名称</span>
            <input v-model="form.attachment_name" type="text" maxlength="200" placeholder="例如：LeetCode 刷题笔记.pdf" />
          </label>
        </div>
      </div>

      <label class="check-field">
        <input v-model="form.is_published" type="checkbox" />
        立即公开（取消勾选则保存为草稿）
      </label>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? '保存中…' : editingId === null ? '发布笔记' : '保存修改' }}
        </button>
        <button type="button" class="btn btn-ghost" :disabled="saving" @click="resetForm">取消</button>
      </div>
    </form>

    <p v-if="loading" class="state-note">正在加载笔记…</p>

    <div v-else-if="!notes.length" class="empty-state">
      <div class="empty-icon" aria-hidden="true">✎</div>
      <h3>还没有学习笔记</h3>
      <p>点击右上角的「新建笔记」，或者使用导入脚本把本地笔记同步上来。</p>
    </div>

    <div v-else class="admin-list">
      <article v-for="note in notes" :key="note.id" class="admin-list-item">
        <div class="item-main">
          <div class="item-title-row">
            <strong>{{ note.title }}</strong>
            <span class="pill" :class="note.is_published ? 'pill-mint' : 'pill-muted'">
              {{ note.is_published ? '已公开' : '草稿' }}
            </span>
            <span v-if="note.category" class="pill">{{ note.category }}</span>
            <span v-if="note.attachment_url" class="pill pill-peach">含附件</span>
          </div>
          <p class="item-sub">
            {{ formatDate(note.updated_at) }} · {{ excerpt(note.summary || note.content.replace(/[#>*`\-\[\]()!]/g, ' '), 70) || '（无正文）' }}
          </p>
        </div>
        <div class="item-actions">
          <button type="button" class="btn btn-ghost" @click="startEdit(note)">编辑</button>
          <button type="button" class="btn btn-danger" @click="remove(note)">删除</button>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.note-editor-head,
.attachment-editor-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.editor-label {
  font-size: 13px;
  font-weight: 800;
  color: var(--purple-deep);
}

.markdown-input {
  width: 100%;
  border: 1.5px solid #eadff1;
  background: var(--surface-soft);
  border-radius: 14px;
  padding: 14px 16px;
  font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.75;
  color: var(--ink);
  resize: vertical;
}

.markdown-input:focus {
  outline: none;
  border-color: var(--purple);
  box-shadow: 0 0 0 4px rgba(138, 107, 193, 0.14);
}

.preview-body {
  margin-top: 0;
  padding: 18px 20px;
  border: 1.5px dashed rgba(138, 107, 193, 0.28);
  border-radius: 16px;
  background: #fffdfb;
  max-height: 640px;
  overflow: auto;
}

.attachment-editor {
  display: grid;
  gap: 10px;
  padding: 16px;
  border-radius: 16px;
  background: #faf5fd;
  border: 1px solid rgba(138, 107, 193, 0.12);
}

.upload-btn {
  cursor: pointer;
}
</style>
