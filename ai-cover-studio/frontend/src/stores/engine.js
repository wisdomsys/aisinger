import { defineStore } from 'pinia'
import { ref } from 'vue'
import { engineApi } from '@/api'

export const useEngineStore = defineStore('engine', () => {
  const engines = ref([])
  const engineStatuses = ref({})
  const loading = ref(false)

  async function fetchEngines() {
    loading.value = true
    try {
      engines.value = await engineApi.list()
    } finally {
      loading.value = false
    }
  }

  async function fetchEngineStatus(engineId) {
    try {
      engineStatuses.value[engineId] = await engineApi.status(engineId)
    } catch {
      engineStatuses.value[engineId] = { status: 'offline' }
    }
  }

  async function fetchEngineModels(engineId) {
    return await engineApi.models(engineId)
  }

  return { engines, engineStatuses, loading, fetchEngines, fetchEngineStatus, fetchEngineModels }
})
