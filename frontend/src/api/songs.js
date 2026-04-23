import apiClient from './index'

export const songsApi = {
  getSongs(params = {}) {
    return apiClient.get('/songs', { params })
  },

  getSongDetail(songId) {
    return apiClient.get(`/songs/${songId}`)
  },

  uploadSong(file, metadata = {}) {
    const formData = new FormData()
    formData.append('file', file)
    if (metadata.title) formData.append('title', metadata.title)
    if (metadata.artist) formData.append('artist', metadata.artist)
    return apiClient.post('/songs/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000
    })
  },

  deleteSong(songId) {
    return apiClient.delete(`/songs/${songId}`)
  },

  getSongAudioUrl(songId) {
    return `${apiClient.defaults.baseURL}/songs/${songId}/audio`
  }
}
