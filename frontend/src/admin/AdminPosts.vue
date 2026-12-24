<script setup lang="ts">
import { nextTick, onMounted, reactive, ref } from 'vue'
import { api } from '../api'
import ImageUploader from '../components/ImageUploader.vue'
import type { Post } from '../types'
import { formatDate, parseTags, todayString } from '../utils'

const posts = ref<Post[]>([])
const loading = ref(true)
const error = ref('')
const notice = ref<{ type: 'success' | 'error'; text: string } | null>(null)
const saving = ref(false)
const showForm = ref(false)
const editingId = ref<number | null>(null)
const formEl = ref<HTMLFormElement | null>(null)

const form = reactive({
  title: '',
  content: '',
  entry_date: todayString(),
  mood: '',
  tags: '',
  cover_url: '',
  is_published: true,
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    posts.value = await api.adminListPosts()
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载记录失败'
  } finally {
    loading.value = false
  }
}

function resetForm() {
  editingId.value = null
  form.title = ''
  form.content = ''
  form.entry_date = todayString()
  form.mood = ''
  form.tags = ''
  form.cover_url = ''
  form.is_published = true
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

function startEdit(post: Post) {
  notice.value = null
  editingId.value = post.id
  form.title = post.title
  form.content = post.content
  form.entry_date = post.entry_date.slice(0, 10)
  form.mood = post.mood
  form.tags = post.tags.join(', ')
  form.cover_url = post.cover_url
  form.is_published = post.is_published
  showForm.value = true
  void scrollToForm()
}

async function submit() {
  notice.value = null
  const title = form.title.trim()
  if (!title) {
    notice.value = { type: 'error', text: '请先填写标题。' }
    return
  }
  saving.value = true
  try {
    const payload = {
      title,
      content: form.content,
      entry_date: form.entry_date || null,
      mood: form.mood.trim(),
      tags: parseTags(form.tags),
      cover_url: form.cover_url,
      is_published: form.is_published,
    }
    if (editingId.value === null) {
      await api.createPost(payload)
      notice.value = { type: 'success', text: form.is_published ? '新记录已发布。' : '草稿已保存。' }
    } else {
      await api.updatePost(editingId.value, payload)
      notice.value = { type: 'success', text: '记录已更新。' }
    }
    resetForm()
    await load()
  } catch (e) {
    notice.value = { type: 'error', text: e instanceof Error ? e.message : '保存失败，请稍后再试' }
  } finally {
    saving.value = false
  }
}

async function remove(post: Post) {
  if (!window.confirm(`确定删除《${post.title}》吗？删除后无法恢复。`)) return
  notice.value = null
  try {
    await api.deletePost(post.id)
    if (editingId.value === post.id) resetForm()
    notice.value = { type: 'success', text: '记录已删除。' }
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
        <h2>日常记录</h2>
        <p>写日记、随笔或想法。取消勾选「立即公开」就会保存为草稿，只在该后台可见。</p>
      </div>
      <button type="button" class="btn btn-primary btn-sm" @click="startCreate">＋ 写一篇记录</button>
    </div>

    <div v-if="notice" class="alert" :class="notice.type">{{ notice.text }}</div>
    <div v-if="error" class="alert error">{{ error }}</div>

    <form v-if="showForm" ref="formEl" class="panel-card card form-grid" @submit.prevent="submit">
      <h3>{{ editingId === null ? '写一篇新记录' : '编辑记录' }}</h3>

      <label class="field">
        <span>标题</span>
        <input v-model="form.title" type="text" maxlength="200" placeholder="给这一天起个名字" />
      </label>

      <div class="form-row-3">
        <label class="field">
          <span>日期</span>
          <input v-model="form.entry_date" type="date" />
        </label>
        <label class="field">
          <span>心情</span>
          <input v-model="form.mood" type="text" maxlength="40" placeholder="例如：开心、平静" />
        </label>
        <label class="field">
          <span>标签</span>
          <input v-model="form.tags" type="text" placeholder="日常, 随笔（逗号分隔）" />
        </label>
      </div>

      <ImageUploader v-model="form.cover_url" label="封面图（可选）" />

      <label class="field">
        <span>正文</span>
        <textarea
          v-model="form.content"
          rows="10"
          maxlength="50000"
          placeholder="今天发生了什么？想到了什么？&#10;换行和空行都会保留。"
        ></textarea>
        <small class="field-hint">暂不支持 Markdown 或 HTML，直接输入文字即可，换行会原样保留。</small>
      </label>

      <label class="check-field">
        <input v-model="form.is_published" type="checkbox" />
        立即公开（取消勾选则保存为草稿）
      </label>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? '保存中…' : editingId === null ? '发布记录' : '保存修改' }}
        </button>
        <button type="button" class="btn btn-ghost" :disabled="saving" @click="resetForm">取消</button>
      </div>
    </form>

    <p v-if="loading" class="state-note">正在加载记录…</p>

    <div v-else-if="!posts.length" class="empty-state">
      <div class="empty-icon" aria-hidden="true">✎</div>
      <h3>还没有记录</h3>
      <p>点击右上角的「写一篇记录」，开始记录第一篇吧。</p>
    </div>

    <div v-else class="admin-list">
      <article v-for="post in posts" :key="post.id" class="admin-list-item">
        <div class="item-main">
          <div class="item-title-row">
            <strong>{{ post.title }}</strong>
            <span class="pill" :class="post.is_published ? 'pill-mint' : 'pill-muted'">
              {{ post.is_published ? '已公开' : '草稿' }}
            </span>
            <span v-if="post.mood" class="pill pill-pink">{{ post.mood }}</span>
          </div>
          <p class="item-sub">
            {{ formatDate(post.entry_date) }}
            <template v-if="post.tags.length"> · {{ post.tags.map((t) => `#${t}`).join(' ') }}</template>
          </p>
        </div>
        <div class="item-actions">
          <button type="button" class="btn btn-ghost" @click="startEdit(post)">编辑</button>
          <button type="button" class="btn btn-danger" @click="remove(post)">删除</button>
        </div>
      </article>
    </div>
  </section>
</template>
