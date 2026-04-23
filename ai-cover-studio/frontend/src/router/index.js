import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [
      {
        path: '',
        name: 'Home',
        component: () => import('@/pages/HomePage.vue'),
        meta: { title: '首页' },
      },
      {
        path: 'create',
        name: 'CreateCover',
        component: () => import('@/pages/CreateCover.vue'),
        meta: { title: '创建翻唱', requiresAuth: true },
      },
      {
        path: 'covers',
        name: 'CoverList',
        component: () => import('@/pages/CoverList.vue'),
        meta: { title: '作品广场' },
      },
      {
        path: 'covers/:id',
        name: 'CoverDetail',
        component: () => import('@/pages/CoverDetail.vue'),
        meta: { title: '作品详情' },
      },
      {
        path: 'voices',
        name: 'VoiceList',
        component: () => import('@/pages/VoiceList.vue'),
        meta: { title: '音色库' },
      },
      {
        path: 'my',
        name: 'MyCovers',
        component: () => import('@/pages/MyCovers.vue'),
        meta: { title: '我的作品', requiresAuth: true },
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/pages/Profile.vue'),
        meta: { title: '个人中心', requiresAuth: true },
      },
    ],
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/pages/LoginPage.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/pages/RegisterPage.vue'),
    meta: { title: '注册' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title || 'AI Cover Studio'} - AI 翻唱工作室`

  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth && !token) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else {
    next()
  }
})

export default router
