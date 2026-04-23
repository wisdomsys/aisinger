import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器 - 自动添加 Token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器 - 统一错误处理
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail || error.message || '请求失败'
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      router.push('/login')
      ElMessage.error('登录已过期，请重新登录')
    } else {
      ElMessage.error(message)
    }
    return Promise.reject(error)
  }
)

// ==================== 认证 API ====================
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  getMe: () => api.get('/auth/me'),
}

// ==================== 用户 API ====================
export const userApi = {
  getProfile: () => api.get('/users/profile'),
  updateProfile: (data) => api.put('/users/profile', data),
  uploadAvatar: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/users/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

// ==================== 翻唱 API ====================
export const coverApi = {
  create: (formData) =>
    api.post('/covers/create', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 600000, // 翻唱任务可能需要较长时间
    }),
  list: (params) => api.get('/covers/list', { params }),
  myCovers: (params) => api.get('/covers/my', { params }),
  detail: (id) => api.get(`/covers/${id}`),
  status: (id) => api.get(`/covers/${id}/status`),
  delete: (id) => api.delete(`/covers/${id}`),
  like: (id) => api.post(`/covers/${id}/like`),
}

// ==================== 音色 API ====================
export const voiceApi = {
  create: (formData) =>
    api.post('/voices/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  list: (params) => api.get('/voices/', { params }),
  detail: (id) => api.get(`/voices/${id}`),
  update: (id, data) => api.put(`/voices/${id}`, data),
  delete: (id) => api.delete(`/voices/${id}`),
}

// ==================== 引擎 API ====================
export const engineApi = {
  list: () => api.get('/engines/list'),
  detail: (id) => api.get(`/engines/${id}`),
  status: (id) => api.get(`/engines/${id}/status`),
  models: (id) => api.get(`/engines/${id}/models`),
}

export default api
