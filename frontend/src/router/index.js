import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false, title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { requiresAuth: false, title: '注册' }
  },
  {
    path: '/',
    component: () => import('@/components/layout/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Home',
        component: () => import('@/views/Home.vue'),
        meta: { title: '首页' }
      },
      {
        path: 'songs/upload',
        name: 'SongUpload',
        component: () => import('@/views/SongUpload.vue'),
        meta: { title: '上传歌曲' }
      },
      {
        path: 'songs',
        name: 'SongList',
        component: () => import('@/views/SongList.vue'),
        meta: { title: '我的歌曲' }
      },
      {
        path: 'covers/create',
        name: 'CoverCreate',
        component: () => import('@/views/CoverCreate.vue'),
        meta: { title: '创建翻唱' }
      },
      {
        path: 'covers',
        name: 'CoverList',
        component: () => import('@/views/CoverList.vue'),
        meta: { title: '我的翻唱' }
      },
      {
        path: 'covers/:id',
        name: 'CoverDetail',
        component: () => import('@/views/CoverDetail.vue'),
        meta: { title: '翻唱详情' }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人中心' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  document.title = `${to.meta.title || 'AICoverHub'} - AICoverHub`

  if (to.meta.requiresAuth !== false && !authStore.isAuthenticated) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if ((to.name === 'Login' || to.name === 'Register') && authStore.isAuthenticated) {
    next({ name: 'Home' })
  } else {
    next()
  }
})

export default router
