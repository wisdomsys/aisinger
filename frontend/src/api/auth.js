import apiClient from './index'

export const authApi = {
  login(username, password) {
    const formData = new URLSearchParams()
    formData.append('username', username)
    formData.append('password', password)
    return apiClient.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
  },

  register(userData) {
    return apiClient.post('/auth/register', userData)
  },

  logout() {
    return apiClient.post('/auth/logout')
  },

  refreshToken(refreshToken) {
    return apiClient.post('/auth/refresh', { refresh_token: refreshToken })
  },

  getUserInfo() {
    return apiClient.get('/auth/me')
  },

  updateProfile(profileData) {
    return apiClient.put('/auth/profile', profileData)
  },

  changePassword(passwordData) {
    return apiClient.post('/auth/change-password', passwordData)
  }
}
