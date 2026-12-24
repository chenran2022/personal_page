<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'

const MUSIC_SRC = '/music/suonian-xinghe.mp3'
const MUSIC_TITLE = '所念皆星河'
const TARGET_VOLUME = 0.55
const FADE_STEP = 0.04
const FADE_INTERVAL = 60

const audioRef = ref<HTMLAudioElement | null>(null)
const buttonRef = ref<HTMLButtonElement | null>(null)
const playing = ref(false)
// 浏览器阻止自动播放时先记下状态，等用户第一次点击/按键再开始播放
const waitingGesture = ref(false)

let fadeTimer: number | undefined
let unlockBound = false
let alive = true

function clearFade() {
  if (fadeTimer !== undefined) {
    window.clearInterval(fadeTimer)
    fadeTimer = undefined
  }
}

function fadeTo(target: number) {
  const el = audioRef.value
  if (!el) return
  clearFade()
  let current = el.volume
  fadeTimer = window.setInterval(() => {
    if (!alive || !audioRef.value) {
      clearFade()
      return
    }
    const diff = target - current
    if (Math.abs(diff) <= FADE_STEP) {
      audioRef.value.volume = Math.min(1, Math.max(0, target))
      clearFade()
      return
    }
    current += Math.sign(diff) * FADE_STEP
    audioRef.value.volume = Math.min(1, Math.max(0, current))
  }, FADE_INTERVAL)
}

async function startPlayback() {
  const el = audioRef.value
  if (!el) return
  try {
    el.volume = 0
    await el.play()
    if (!alive) return
    playing.value = true
    waitingGesture.value = false
    unbindUnlock()
    fadeTo(TARGET_VOLUME)
  } catch {
    // 没有用户手势时浏览器会拒绝 play()，等第一次交互再试
    playing.value = false
    waitingGesture.value = alive
    bindUnlock()
  }
}

function pausePlayback() {
  audioRef.value?.pause()
  playing.value = false
  clearFade()
  if (audioRef.value) audioRef.value.volume = TARGET_VOLUME
}

function toggle() {
  const el = audioRef.value
  if (!el) return
  if (el.paused) {
    void startPlayback()
  } else {
    pausePlayback()
  }
}

// 点击按钮本身交给 click 处理，避免 pointerdown 先播放又被 click 暂停
function isButtonEvent(event: Event) {
  const target = event.target
  return target instanceof Node && !!buttonRef.value?.contains(target)
}

function handleFirstGesture(event: Event) {
  if (!waitingGesture.value || isButtonEvent(event)) return
  void startPlayback()
}

function bindUnlock() {
  if (unlockBound) return
  unlockBound = true
  window.addEventListener('pointerdown', handleFirstGesture, true)
  window.addEventListener('keydown', handleFirstGesture, true)
}

function unbindUnlock() {
  if (!unlockBound) return
  unlockBound = false
  window.removeEventListener('pointerdown', handleFirstGesture, true)
  window.removeEventListener('keydown', handleFirstGesture, true)
}

onMounted(() => {
  alive = true
  // 页面打开先尝试自动播放；被拦截时按钮会显示脉动提示
  void startPlayback()
})

onBeforeUnmount(() => {
  alive = false
  clearFade()
  unbindUnlock()
  audioRef.value?.pause()
})
</script>

<template>
  <div
    class="music-widget"
    :class="{ 'is-playing': playing, 'is-waiting': waitingGesture }"
  >
    <span class="music-tip" role="status">
      {{ playing ? `${MUSIC_TITLE} · 点击暂停` : `${MUSIC_TITLE} · 点击播放` }}
    </span>
    <audio
      ref="audioRef"
      :src="MUSIC_SRC"
      loop
      preload="auto"
      playsinline
    ></audio>
    <button
      ref="buttonRef"
      type="button"
      class="music-btn"
      :aria-label="playing ? `暂停背景音乐：${MUSIC_TITLE}` : `播放背景音乐：${MUSIC_TITLE}`"
      :aria-pressed="playing"
      @click="toggle"
    >
      <span class="music-pulse" aria-hidden="true"></span>
      <span class="music-disc" aria-hidden="true"></span>
      <span class="music-icon" aria-hidden="true">
        <svg v-if="playing" viewBox="0 0 24 24" fill="currentColor">
          <rect x="6" y="5" width="4.2" height="14" rx="1.6" />
          <rect x="13.8" y="5" width="4.2" height="14" rx="1.6" />
        </svg>
        <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 18V5l11-2v12" />
          <circle cx="6.5" cy="18" r="3" />
          <circle cx="17.5" cy="15.5" r="3" />
        </svg>
      </span>
    </button>
  </div>
</template>

<style scoped>
.music-widget {
  position: fixed;
  right: 24px;
  bottom: 24px;
  z-index: 50;
  display: flex;
  align-items: center;
}

.music-btn {
  position: relative;
  width: 58px;
  height: 58px;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: transparent;
  display: grid;
  place-items: center;
  cursor: pointer;
  box-shadow: 0 14px 30px rgba(93, 68, 123, 0.24);
  transition: transform 0.22s ease, box-shadow 0.22s ease;
  -webkit-tap-highlight-color: transparent;
}

.music-btn:hover {
  transform: translateY(-3px) scale(1.04);
  box-shadow: 0 18px 36px rgba(93, 68, 123, 0.3);
}

.music-btn:active {
  transform: scale(0.95);
}

.music-btn:focus-visible {
  outline: 3px solid var(--pink-soft);
  outline-offset: 4px;
}

.music-disc {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 3px solid rgba(255, 255, 255, 0.92);
  background:
    repeating-radial-gradient(
      circle at 50% 50%,
      rgba(255, 255, 255, 0.22) 0 1.5px,
      transparent 1.5px 6px
    ),
    conic-gradient(from 0deg, #c4a5ea, #f6aebb, #ffd7b0, #f6aebb, #c4a5ea);
  box-shadow: inset 0 0 0 1px rgba(138, 107, 193, 0.16);
  animation: music-spin 7s linear infinite;
  animation-play-state: paused;
}

.music-disc::after {
  content: '';
  position: absolute;
  inset: 26%;
  border-radius: 50%;
  background: #fffdfb;
  box-shadow: 0 2px 6px rgba(93, 68, 123, 0.18);
}

.is-playing .music-disc {
  animation-play-state: running;
}

.music-icon {
  position: relative;
  z-index: 1;
  display: grid;
  place-items: center;
  color: var(--purple-deep);
  pointer-events: none;
}

.music-icon svg {
  width: 19px;
  height: 19px;
  display: block;
}

.music-pulse {
  position: absolute;
  inset: -5px;
  border-radius: 50%;
  border: 2px solid rgba(240, 139, 157, 0.6);
  opacity: 0;
  pointer-events: none;
}

.is-waiting .music-pulse {
  animation: music-pulse 2.2s ease-out infinite;
}

.music-tip {
  position: absolute;
  right: 0;
  bottom: calc(100% + 12px);
  padding: 6px 11px;
  border-radius: 10px;
  background: rgba(50, 41, 74, 0.9);
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  line-height: 1.4;
  white-space: nowrap;
  opacity: 0;
  transform: translateY(4px);
  pointer-events: none;
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.music-widget:hover .music-tip,
.music-widget:focus-within .music-tip {
  opacity: 1;
  transform: translateY(0);
}

@keyframes music-spin {
  to {
    transform: rotate(360deg);
  }
}

@keyframes music-pulse {
  0% {
    transform: scale(0.94);
    opacity: 0.85;
  }
  70%,
  100% {
    transform: scale(1.28);
    opacity: 0;
  }
}

@media (max-width: 720px) {
  .music-widget {
    right: calc(16px + env(safe-area-inset-right, 0px));
    bottom: calc(18px + env(safe-area-inset-bottom, 0px));
  }

  .music-btn {
    width: 50px;
    height: 50px;
  }

  .music-icon svg {
    width: 17px;
    height: 17px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .music-disc {
    animation: none;
  }
}
</style>
