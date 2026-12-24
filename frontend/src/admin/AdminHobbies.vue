<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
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
  parent_id: null as number | null,
  category: '',
  description: '',
  emoji: '',
  image_url: '',
  link: '',
  sort_order: 0,
})

const parentOptions = computed(() =>
  hobbies.value.filter(
    (hobby) => hobby.parent_id === null && hobby.id !== editingId.value,
  ),
)

const editingHasChildren = computed(
  () =>
    editingId.value !== null &&
    hobbies.value.some((hobby) => hobby.parent_id === editingId.value),
)

// 后台列表按「一级卡片 -> 它的子卡片」顺序展示，方便看清层级
const orderedHobbies = computed(() => {
  const roots = hobbies.value.filter((hobby) => hobby.parent_id === null)
  const rootIds = new Set(roots.map((root) => root.id))
  const rows: { hobby: Hobby; parentTitle: string }[] = []
  for (const root of roots) {
    rows.push({ hobby: root, parentTitle: '' })
    for (const child of hobbies.value.filter((hobby) => hobby.parent_id === root.id)) {
      rows.push({ hobby: child, parentTitle: root.title })
    }
  }
  for (const orphan of hobbies.value.filter(
    (hobby) => hobby.parent_id !== null && !rootIds.has(hobby.parent_id),
  )) {
    rows.push({ hobby: orphan, parentTitle: '' })
  }
  return rows
})

function childCount(hobby: Hobby): number {
  return hobbies.value.filter((item) => item.parent_id === hobby.id).length
}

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
  form.parent_id = null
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

function startCreate(parent?: Hobby) {
  notice.value = null
  resetForm()
  if (parent) form.parent_id = parent.id
  showForm.value = true
  void scrollToForm()
}

function startEdit(hobby: Hobby) {
  notice.value = null
  editingId.value = hobby.id
  form.title = hobby.title
  form.parent_id = hobby.parent_id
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
    parent_id: form.parent_id,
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
  const children = childCount(hobby)
  const extra = children ? `以及它下面的 ${children} 个子卡片` : ''
  if (!window.confirm(`确定删除「${hobby.title}」${extra}吗？删除后无法恢复。`)) return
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
        <p>
          一级卡片（音乐、游戏、动漫）可以再挂子卡片（例如游戏里的 CF、原神）。不选所属分类就是一级卡片。
        </p>
      </div>
      <button type="button" class="btn btn-primary btn-sm" @click="startCreate()">＋ 新增兴趣</button>
    </div>

    <div v-if="notice" class="alert" :class="notice.type">{{ notice.text }}</div>
    <div v-if="error" class="alert error">{{ error }}</div>

    <form v-if="showForm" ref="formEl" class="panel-card card form-grid" @submit.prevent="submit">
      <h3>{{ editingId === null ? '新增兴趣条目' : '编辑兴趣条目' }}</h3>

      <div class="form-row-3">
        <label class="field">
          <span>名称</span>
          <input v-model="form.title" type="text" maxlength="120" placeholder="例如：音乐、游戏、原神" />
        </label>
        <label class="field">
          <span>所属分类（可选）</span>
          <select v-model="form.parent_id" :disabled="editingHasChildren">
            <option :value="null">无 —— 作为一级卡片</option>
            <option v-for="opt in parentOptions" :key="opt.id" :value="opt.id">
              {{ opt.emoji }} {{ opt.title }}
            </option>
          </select>
        </label>
        <label class="field">
          <span>Emoji 图标（可选）</span>
          <input v-model="form.emoji" type="text" maxlength="8" placeholder="例如：♫ 或 🎮" />
        </label>
      </div>
      <p class="field-hint">
        {{
          editingHasChildren
            ? '这个卡片下面已经有子卡片，不能再归到其他分类下。'
            : '留空会显示成独立的一级卡片；选择「游戏」等一级卡片后，它会出现在该卡片内部。'
        }}
      </p>

      <ImageUploader v-model="form.image_url" label="配图（可选）" hint="不上传图片时会显示 Emoji 图标；最大 5MB" />

      <div class="form-row-3">
        <label class="field">
          <span>分类标签（可选）</span>
          <input v-model="form.category" type="text" maxlength="60" placeholder="例如：MUSIC、GAMES" />
        </label>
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
      <article
        v-for="row in orderedHobbies"
        :key="row.hobby.id"
        class="admin-list-item"
        :class="{ 'is-child': row.parentTitle }"
      >
        <div class="item-main">
          <div class="item-title-row">
            <strong>{{ row.hobby.emoji }} {{ row.hobby.title }}</strong>
            <span v-if="row.parentTitle" class="pill">↳ 属于：{{ row.parentTitle }}</span>
            <span v-else-if="childCount(row.hobby)" class="pill pill-mint">
              {{ childCount(row.hobby) }} 个子卡片
            </span>
            <span v-if="row.hobby.category" class="pill">{{ row.hobby.category }}</span>
          </div>
          <p class="item-sub">
            排序 {{ row.hobby.sort_order }}
            <template v-if="row.hobby.description"> · {{ row.hobby.description.slice(0, 28) }}{{ row.hobby.description.length > 28 ? '…' : '' }}</template>
            <template v-if="row.hobby.image_url"> · 已上传配图</template>
            <template v-if="row.hobby.link"> · 有链接</template>
          </p>
        </div>
        <div class="item-actions">
          <button
            v-if="!row.hobby.parent_id"
            type="button"
            class="btn btn-ghost"
            @click="startCreate(row.hobby)"
          >
            ＋ 子卡片
          </button>
          <button type="button" class="btn btn-ghost" @click="startEdit(row.hobby)">编辑</button>
          <button type="button" class="btn btn-danger" @click="remove(row.hobby)">删除</button>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.admin-list-item.is-child {
  margin-left: 30px;
  background: rgba(246, 240, 251, 0.78);
}

@media (max-width: 600px) {
  .admin-list-item.is-child {
    margin-left: 14px;
  }
}
</style>
