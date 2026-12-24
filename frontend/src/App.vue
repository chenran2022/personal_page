<script setup lang="ts">
const cards = [
  { icon: '✦', title: '日常记录', text: '把平凡的日子收集成时间线。' },
  { icon: '▣', title: '面试简历', text: '整理经历、技能与正在做的项目。' },
  { icon: '♫', title: '兴趣档案', text: '音乐、游戏、动漫和喜欢的角色。' },
]
</script>
<template>
  <main>
    <nav><strong>CR / PERSONAL</strong><div><a href="#about">关于我</a><a href="#records">记录</a><a href="#hobbies">兴趣</a></div></nav>
    <section class="hero"><div><p class="eyebrow">WELCOME TO MY LITTLE UNIVERSE</p><h1>你好，我是<br><span>你的昵称</span> ✨</h1><p class="intro">记录生活，探索兴趣，持续创造。这里是我的个人角落，也是一份不断更新的自我介绍。</p><button>认识一下 →</button></div><div class="avatar">✦<small>YOUR AVATAR</small></div></section>
    <section id="records" class="cards"><article v-for="card in cards" :key="card.title"><i>{{ card.icon }}</i><h2>{{ card.title }}</h2><p>{{ card.text }}</p><a href="#">进入页面 →</a></article></section>
    <section id="about" class="quote"><p>“每一次记录，都是给未来自己的小小礼物。”</p><span>— personal archive</span></section>
    <footer>© 2025 Your Name · Built with Vue & FastAPI</footer>
  </main>
</template>
