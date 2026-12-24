import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('./views/HomeView.vue'),
      meta: { title: '首页' },
    },
    {
      path: '/diary',
      name: 'diary',
      component: () => import('./views/DiaryView.vue'),
      meta: { title: '日常记录' },
    },
    {
      path: '/diary/:id',
      name: 'diary-detail',
      component: () => import('./views/DiaryDetailView.vue'),
      meta: { title: '日常记录' },
    },
    {
      path: '/notes',
      name: 'notes',
      component: () => import('./views/NotesView.vue'),
      meta: { title: '学习笔记' },
    },
    {
      path: '/notes/:id',
      name: 'note-detail',
      component: () => import('./views/NoteDetailView.vue'),
      meta: { title: '学习笔记' },
    },
    {
      path: '/resume',
      name: 'resume',
      component: () => import('./views/ResumeView.vue'),
      meta: { title: '面试简历' },
    },
    {
      path: '/hobbies',
      name: 'hobbies',
      component: () => import('./views/HobbiesView.vue'),
      meta: { title: '兴趣档案' },
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('./views/AdminView.vue'),
      meta: { title: '内容管理', admin: true },
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

router.afterEach((to) => {
  const pageTitle = typeof to.meta.title === 'string' ? to.meta.title : ''
  document.title = pageTitle ? `${pageTitle} · 我的小小宇宙` : '我的小小宇宙 · Personal Page'
})

export default router
