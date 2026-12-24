<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { api } from '../api'
import ImageUploader from '../components/ImageUploader.vue'
import ResumeUploader from '../components/ResumeUploader.vue'
import type { ProfilePayload } from '../types'

const form = reactive<ProfilePayload>({
  name: '',
  tagline: '',
  bio: '',
  avatar_url: '',
  location: '',
  email: '',
  github_url: '',
  resume_url: '',
  quote: '',
  quote_author: '',
})

const loading = ref(true)
const saving = ref(false)
const error = ref('')
const success = ref('')

onMounted(async () => {
  try {
    const profile = await api.getProfile()
    form.name = profile.name
    form.tagline = profile.tagline
    form.bio = profile.bio
    form.avatar_url = profile.avatar_url
    form.location = profile.location
    form.email = profile.email
    form.github_url = profile.github_url
    form.resume_url = profile.resume_url
    form.quote = profile.quote
    form.quote_author = profile.quote_author
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载个人资料失败'
  } finally {
    loading.value = false
  }
})

async function save() {
  saving.value = true
  error.value = ''
  success.value = ''
  try {
    const updated = await api.updateProfile({ ...form })
    form.quote = updated.quote
    form.quote_author = updated.quote_author
    success.value = '资料已保存，主页会立即同步更新。'
  } catch (e) {
    error.value = e instanceof Error ? e.message : '保存失败，请稍后再试'
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <section class="admin-panel">
    <div class="panel-head">
      <div>
        <h2>个人资料</h2>
        <p>这些信息会出现在首页和简历页。留空的字段会在前台使用默认文案，之后随时可以回来补充。</p>
      </div>
    </div>

    <div v-if="error" class="alert error">{{ error }}</div>
    <div v-if="success" class="alert success">{{ success }}</div>

    <p v-if="loading" class="state-note">正在加载个人资料…</p>

    <form v-else class="panel-card card form-grid" @submit.prevent="save">
      <ImageUploader
        v-model="form.avatar_url"
        label="头像"
        hint="留空时首页会显示默认占位头像；支持 JPG / PNG / GIF / WebP，最大 5MB"
      />

      <div class="form-row">
        <label class="field">
          <span>昵称</span>
          <input v-model="form.name" type="text" maxlength="80" placeholder="例如：小然" />
        </label>
        <label class="field">
          <span>一句话签名</span>
          <input v-model="form.tagline" type="text" maxlength="200" placeholder="显示在首页名字下方" />
        </label>
      </div>

      <div class="form-row">
        <label class="field">
          <span>所在城市</span>
          <input v-model="form.location" type="text" maxlength="120" placeholder="例如：杭州" />
        </label>
        <label class="field">
          <span>邮箱</span>
          <input v-model="form.email" type="email" maxlength="200" placeholder="name@example.com" />
        </label>
      </div>

      <label class="field">
        <span>GitHub 链接</span>
        <input v-model="form.github_url" type="text" maxlength="300" placeholder="https://github.com/your-name" />
      </label>

      <ResumeUploader v-model="form.resume_url" />

      <label class="field">
        <span>个人简介</span>
        <textarea
          v-model="form.bio"
          rows="4"
          maxlength="5000"
          placeholder="介绍一下自己：在做什么、关心什么、最近在学什么。"
        ></textarea>
      </label>

      <div class="form-row">
        <label class="field">
          <span>首页引言</span>
          <input v-model="form.quote" type="text" maxlength="300" placeholder="一句喜欢的话" />
        </label>
        <label class="field">
          <span>引言署名</span>
          <input v-model="form.quote_author" type="text" maxlength="120" placeholder="— personal archive" />
        </label>
      </div>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? '保存中…' : '保存资料' }}
        </button>
      </div>
    </form>
  </section>
</template>
