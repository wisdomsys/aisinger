import apiClient from './index'

export const coversApi = {
  getCovers(params = {}) {
    return apiClient.get('/covers', { params })
  },

  getCoverDetail(coverId) {
    return apiClient.get(`/covers/${coverId}`)
  },

  createCover(coverData) {
    return apiClient.post('/covers', coverData)
  },

  deleteCover(coverId) {
    return apiClient.delete(`/covers/${coverId}`)
  },

  downloadCover(coverId) {
    return apiClient.get(`/covers/${coverId}/download`, {
      responseType: 'blob'
    })
  },

  cancelCover(coverId) {
    return apiClient.post(`/covers/${coverId}/cancel`)
  },

  getCoverAudioUrl(coverId) {
    return `${apiClient.defaults.baseURL}/covers/${coverId}/audio`
  }
}
