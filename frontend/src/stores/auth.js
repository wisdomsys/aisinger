import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const refreshToken = ref(localStorage.getItem('refreshToken') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isAuthenticated = computed(() => !!token.value)
  const username = computed(() => user.value?.username || '')

  function setAuth(accessToken, newRefreshToken, userData) {
    token.value = accessToken
    refreshToken.value = newRefreshToken
    user.value = userData
    localStorage.setItem('token', accessToken)
    localStorage.setItem('refreshToken', newRefreshToken)
    localStorage.setItem('user', JSON.stringify(userData))
  }

  function clearAuth() {
    token.value = ''
    refreshToken.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('user')
  }

  async function login(usernameVal, password) {
    try {
      const res = await authApi.login(usernameVal, password)
      setAuth(res.data.access_token, res.data.refresh_token, res.data.user)
      return res.data
    } catch (error) {
      throw error
    }
  }

  async function register(userData) {
    try {
      const res = await authApi.register(userData)
      setAuth(res.data.access_token, res.data.refresh_token, res.data.user)
      return res.data
    } catch (error) {
      throw error
    }
  }

  async function logout() {
    try {
      await authApi.logout()
    } catch (error) {
      console.error('Logout API error:', error)
    } finally {
      clearAuth()
      router.push({ name: 'Login' })
    }
  }

  async function refreshAccessToken() {
    if (!refreshToken.value) {
      clearAuth()
      return
    }
    try {
      const res = await authApi.refreshToken(refreshToken.value)
      token.value = res.data.access_token
      localStorage.setItem('token', res.data.access_token)
      if (res.data.refresh_token) {
        refreshToken.value = res.data.refresh_token
        localStorage.setItem('refreshToken', res.data.refresh_token)
      }
    } catch (error) {
      clearAuth()
      router.push({ name: 'Login' })
    }
  }

  async function checkAuth() {
    if (!token.value) return
    try {
      const res = await authApi.getUserInfo()
      user.value = res.data
      localStorage.setItem('user', JSON.stringify(res.data))
    } catch (error) {
      if (error.response?.status === 401) {
        await refreshAccessToken()
      } else {
        clearAuth()
      }
    }
  }

  async function updateProfile(profileData) {
    try {
      const res = await authApi.updateProfile(profileData)
      user.value = res.data
      localStorage.setItem('user', JSON.stringify(res.data))
      return res.data
    } catch (error) {
      throw error
    }
  }

  async function changePassword(passwordData) {
    try {
      await authApi.changePassword(passwordData)
    } catch (error) {
      throw error
    }
  }

  return {
    token,
    refreshToken,
    user,
    isAuthenticated,
    username,
    login,
    register,
    logout,
    refreshAccessToken,
    checkAuth,
    updateProfile,
    changePassword,
    setAuth,
    clearAuth
  }
})
