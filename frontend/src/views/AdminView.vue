<script setup lang="ts">
import { markRaw, onBeforeUnmount, onMounted, ref } from 'vue'
import AdminHobbies from '../admin/AdminHobbies.vue'
import AdminNotes from '../admin/AdminNotes.vue'
import AdminPosts from '../admin/AdminPosts.vue'
import AdminProfile from '../admin/AdminProfile.vue'
import AdminResume from '../admin/AdminResume.vue'
import { api, getToken, setToken } from '../api'
import '../admin.css'

type TabKey = 'profile' | 'posts' | 'notes' | 'resume' | 'hobbies'

const tabs: { key: TabKey; label: string; icon: string }[] = [
  { key: 'profile', label: '个人资料', icon: '✦' },
  { key: 'posts', label: '日常记录', icon: '✎' },
  { key: 'notes', label: '学习笔记', icon: '▤' },
  { key: 'resume', label: '简历', icon: '▣' },
  { key: 'hobbies', label: '兴趣档案', icon: '♫' },
]

const tabComponents = {
  profile: markRaw(AdminProfile),
  posts: markRaw(AdminPosts),
  notes: markRaw(AdminNotes),
  resume: markRaw(AdminResume),
  hobbies: markRaw(AdminHobbies),
}

const checking = ref(true)
const adminName = ref('')
const activeTab = ref<TabKey>('profile')

const loginUsername = ref('')
const loginPassword = ref('')
const loginError = ref('')
const loggingIn = ref(false)

function handleUnauthorized() {
  adminName.value = ''
  loginPassword.value = ''
  loginError.value = '登录已过期，请重新登录。'
  activeTab.value = 'profile'
}

onMounted(async () => {
  window.addEventListener('pp:unauthorized', handleUnauthorized)
  if (getToken()) {
    try {
      const me = await api.me()
      adminName.value = me.username
    } catch {
      setToken(null)
    }
  }
  checking.value = false
})

onBeforeUnmount(() => {
  window.removeEventListener('pp:unauthorized', handleUnauthorized)
})

async function submitLogin() {
  loginError.value = ''
  const username = loginUsername.value.trim()
  if (!username || !loginPassword.value) {
    loginError.value = '请输入用户名和密码。'
    return
  }
  loggingIn.value = true
  try {
    const result = await api.login(username, loginPassword.value)
    setToken(result.access_token)
    adminName.value = username
    loginPassword.value = ''
    activeTab.value = 'profile'
  } catch (e) {
    loginError.value = e instanceof Error ? e.message : '登录失败，请稍后再试'
  } finally {
    loggingIn.value = false
  }
}

function logout() {
  setToken(null)
  adminName.value = ''
  loginUsername.value = ''
  loginPassword.value = ''
  loginError.value = ''
}
</script>

<template>
  <div v-if="checking" class="admin-checking">正在确认登录状态…</div>

  <main v-else-if="!adminName" class="admin-login">
    <div class="login-card card">
      <div class="login-brand">
        <span class="brand-mark">✦</span>
        <div>
          <p class="eyebrow">ADMIN</p>
          <h1>内容管理</h1>
        </div>
      </div>
      <p class="login-sub">登录后可以更新个人资料、日常记录、学习笔记、简历和兴趣档案。</p>

      <form class="form-grid" @submit.prevent="submitLogin">
        <label class="field">
          <span>用户名</span>
          <input v-model="loginUsername" type="text" autocomplete="username" placeholder="请输入管理员用户名" />
        </label>
        <label class="field">
          <span>密码</span>
          <input v-model="loginPassword" type="password" autocomplete="current-password" placeholder="请输入密码" />
        </label>
        <div v-if="loginError" class="alert error">{{ loginError }}</div>
        <button type="submit" class="btn btn-primary btn-block" :disabled="loggingIn">
          {{ loggingIn ? '登录中…' : '登录后台' }}
        </button>
      </form>

      <p class="login-hint">账号密码来自服务端环境变量，可在部署时自行修改。</p>
      <RouterLink to="/" class="login-back">← 回到主页</RouterLink>
    </div>
  </main>

  <div v-else class="admin-shell">
    <header class="admin-top">
      <div class="container admin-top-inner">
        <div class="admin-title">
          <span class="brand-mark">✦</span>
          <div>
            <strong>内容管理</strong>
            <small>已登录：{{ adminName }}</small>
          </div>
        </div>
        <div class="admin-top-actions">
          <RouterLink to="/" target="_blank" class="btn btn-ghost btn-sm">查看主页 ↗</RouterLink>
          <button type="button" class="btn btn-danger btn-sm" @click="logout">退出登录</button>
        </div>
      </div>
    </header>

    <nav class="admin-tabs" aria-label="管理模块">
      <div class="container admin-tabs-inner">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          type="button"
          class="admin-tab"
          :class="{ active: activeTab === tab.key }"
          @click="activeTab = tab.key"
        >
          <span aria-hidden="true">{{ tab.icon }}</span>{{ tab.label }}
        </button>
      </div>
    </nav>

    <main class="container admin-content">
      <component :is="tabComponents[activeTab]" />
    </main>
  </div>
</template>
