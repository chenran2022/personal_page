<script setup lang="ts">
import { nextTick, onMounted, reactive, ref } from 'vue'
import { api } from '../api'
import ImageUploader from '../components/ImageUploader.vue'
import type { Hobby, HobbyPayload } from '../types'

const hobbies = ref<Hobby[]>([])
const loading = ref(true)
const error = ref('')
const notice = ref<{ type: 'success' | 'error'; text: string } | null>(null)
const saving = ref(false)
const showForm = ref(false)
const editingId = ref<number | null>(null)
const formEl = ref<HTMLFormElement | null>(null)

const form = reactive({
  title: '',
  category: '',
  description: '',
  emoji: '',
  image_url: '',
  link: '',
  sort_order: 0,
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    hobbies.value = await api.adminListHobbies()
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载兴趣条目失败'
  } finally {
    loading.value = false
  }
}

function resetForm() {
  editingId.value = null
  form.title = ''
  form.category = ''
  form.description = ''
  form.emoji = ''
  form.image_url = ''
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

function startEdit(hobby: Hobby) {
  notice.value = null
  editingId.value = hobby.id
  form.title = hobby.title
  form.category = hobby.category
  form.description = hobby.description
  form.emoji = hobby.emoji
  form.image_url = hobby.image_url
  form.link = hobby.link
  form.sort_order = hobby.sort_order
  showForm.value = true
  void scrollToForm()
}

async function submit() {
  notice.value = null
  const title = form.title.trim()
  if (!title) {
    notice.value = { type: 'error', text: '请填写名称。' }
    return
  }
  const payload: HobbyPayload = {
    title,
    category: form.category.trim(),
    description: form.description,
    emoji: form.emoji.trim(),
    image_url: form.image_url,
    link: form.link.trim(),
    sort_order: Number(form.sort_order) || 0,
  }
  saving.value = true
  try {
    if (editingId.value === null) {
      await api.createHobby(payload)
      notice.value = { type: 'success', text: '兴趣条目已添加。' }
    } else {
      await api.updateHobby(editingId.value, payload)
      notice.value = { type: 'success', text: '兴趣条目已更新。' }
    }
    resetForm()
    await load()
  } catch (e) {
    notice.value = { type: 'error', text: e instanceof Error ? e.message : '保存失败，请稍后再试' }
  } finally {
    saving.value = false
  }
}

async function remove(hobby: Hobby) {
  if (!window.confirm(`确定删除「${hobby.title}」吗？删除后无法恢复。`)) return
  notice.value = null
  try {
    await api.deleteHobby(hobby.id)
    if (editingId.value === hobby.id) resetForm()
    notice.value = { type: 'success', text: '兴趣条目已删除。' }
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
        <h2>兴趣档案</h2>
        <p>音乐、游戏、动漫或任何让你眼睛发光的小事。可以配一张图，也可以只留一个 emoji。</p>
      </div>
      <button type="button" class="btn btn-primary btn-sm" @click="startCreate">＋ 新增兴趣</button>
    </div>

    <div v-if="notice" class="alert" :class="notice.type">{{ notice.text }}</div>
    <div v-if="error" class="alert error">{{ error }}</div>

    <form v-if="showForm" ref="formEl" class="panel-card card form-grid" @submit.prevent="submit">
      <h3>{{ editingId === null ? '新增兴趣条目' : '编辑兴趣条目' }}</h3>

      <div class="form-row-3">
        <label class="field">
          <span>名称</span>
          <input v-model="form.title" type="text" maxlength="120" placeholder="例如：独立音乐" />
        </label>
        <label class="field">
          <span>分类（可选）</span>
          <input v-model="form.category" type="text" maxlength="60" placeholder="例如：音乐、游戏、动漫" />
        </label>
        <label class="field">
          <span>Emoji 图标（可选）</span>
          <input v-model="form.emoji" type="text" maxlength="8" placeholder="例如：♫ 或 🎮" />
        </label>
      </div>

      <ImageUploader v-model="form.image_url" label="配图（可选）" hint="不上传图片时会显示 Emoji 图标；最大 5MB" />

      <div class="form-row">
        <label class="field">
          <span>相关链接（可选）</span>
          <input v-model="form.link" type="text" maxlength="500" placeholder="歌单、主页或作品链接" />
        </label>
        <label class="field">
          <span>排序（数字越小越靠前）</span>
          <input v-model.number="form.sort_order" type="number" min="-9999" max="9999" />
        </label>
      </div>

      <label class="field">
        <span>描述（可选）</span>
        <textarea
          v-model="form.description"
          rows="3"
          maxlength="3000"
          placeholder="喜欢它的什么？有什么想推荐的作品？"
        ></textarea>
      </label>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? '保存中…' : editingId === null ? '添加兴趣' : '保存修改' }}
        </button>
        <button type="button" class="btn btn-ghost" :disabled="saving" @click="resetForm">取消</button>
      </div>
    </form>

    <p v-if="loading" class="state-note">正在加载兴趣条目…</p>

    <div v-else-if="!hobbies.length" class="empty-state">
      <div class="empty-icon" aria-hidden="true">♫</div>
      <h3>兴趣档案还空着</h3>
      <p>点击右上角的「新增兴趣」，把喜欢的音乐、游戏或角色收藏进来。</p>
    </div>

    <div v-else class="admin-list">
      <article v-for="hobby in hobbies" :key="hobby.id" class="admin-list-item">
        <div class="item-main">
          <div class="item-title-row">
            <strong>{{ hobby.emoji }} {{ hobby.title }}</strong>
            <span v-if="hobby.category" class="pill">{{ hobby.category }}</span>
          </div>
          <p class="item-sub">
            排序 {{ hobby.sort_order }}
            <template v-if="hobby.image_url"> · 已上传配图</template>
            <template v-if="hobby.link"> · 有链接</template>
          </p>
        </div>
        <div class="item-actions">
          <button type="button" class="btn btn-ghost" @click="startEdit(hobby)">编辑</button>
          <button type="button" class="btn btn-danger" @click="remove(hobby)">删除</button>
        </div>
      </article>
    </div>
  </section>
</template>
