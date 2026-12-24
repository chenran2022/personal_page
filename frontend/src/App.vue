<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import SiteFooter from './components/SiteFooter.vue'
import SiteHeader from './components/SiteHeader.vue'

const route = useRoute()
const isAdmin = computed(() => route.meta.admin === true)
const isHome = computed(() => route.name === 'home')
</script>

<template>
  <div class="app-shell" :class="{ 'is-home': isHome }">
    <SiteHeader v-if="!isAdmin" />
    <router-view v-slot="{ Component }">
      <transition name="page" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
    <SiteFooter v-if="!isAdmin" />
  </div>
</template>
