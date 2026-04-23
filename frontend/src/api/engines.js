import apiClient from './index'

export const enginesApi = {
  getEngines() {
    return apiClient.get('/engines')
  },

  getEngineDetail(engineType) {
    return apiClient.get(`/engines/${engineType}`)
  },

  getVoiceModels(engineType) {
    return apiClient.get(`/engines/${engineType}/models`)
  },

  getRvcModels() {
    return apiClient.get('/engines/rvc/models')
  },

  uploadRvcModel(file, metadata = {}) {
    const formData = new FormData()
    formData.append('file', file)
    if (metadata.name) formData.append('name', metadata.name)
    return apiClient.post('/engines/rvc/models/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000
    })
  },

  deleteRvcModel(modelId) {
    return apiClient.delete(`/engines/rvc/models/${modelId}`)
  },

  getEngineStatus(engineType) {
    return apiClient.get(`/engines/${engineType}/status`)
  }
}
