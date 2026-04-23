import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { coversApi } from '@/api/covers'
import { TASK_STATUS } from '@/utils/constants'

export const useCoverStore = defineStore('cover', () => {
  const covers = ref([])
  const currentCover = ref(null)
  const loading = ref(false)
  const pagination = ref({
    page: 1,
    pageSize: 12,
    total: 0
  })

  const processingCovers = computed(() =>
    covers.value.filter(c => c.status === TASK_STATUS.PROCESSING)
  )

  const completedCovers = computed(() =>
    covers.value.filter(c => c.status === TASK_STATUS.COMPLETED)
  )

  async function fetchCovers(params = {}) {
    loading.value = true
    try {
      const res = await coversApi.getCovers({
        page: pagination.value.page,
        page_size: pagination.value.pageSize,
        ...params
      })
      covers.value = res.data.items || res.data
      pagination.value.total = res.data.total || covers.value.length
      return res.data
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  async function createCover(coverData) {
    loading.value = true
    try {
      const res = await coversApi.createCover(coverData)
      covers.value.unshift(res.data)
      pagination.value.total += 1
      return res.data
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  async function getCoverDetail(coverId) {
    loading.value = true
    try {
      const res = await coversApi.getCoverDetail(coverId)
      currentCover.value = res.data
      return res.data
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  async function deleteCover(coverId) {
    try {
      await coversApi.deleteCover(coverId)
      covers.value = covers.value.filter(c => c.id !== coverId)
      pagination.value.total -= 1
    } catch (error) {
      throw error
    }
  }

  async function downloadCover(coverId) {
    try {
      const res = await coversApi.downloadCover(coverId)
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', currentCover.value?.output_filename || `cover_${coverId}.wav`)
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      throw error
    }
  }

  function updateCoverProgress(coverId, progress) {
    const cover = covers.value.find(c => c.id === coverId)
    if (cover) {
      cover.progress = progress.progress
      cover.status = progress.status
      cover.message = progress.message
    }
    if (currentCover.value && currentCover.value.id === coverId) {
      currentCover.value.progress = progress.progress
      currentCover.value.status = progress.status
      currentCover.value.message = progress.message
    }
  }

  function setCurrentCover(cover) {
    currentCover.value = cover
  }

  function resetPagination() {
    pagination.value = { page: 1, pageSize: 12, total: 0 }
  }

  return {
    covers,
    currentCover,
    loading,
    pagination,
    processingCovers,
    completedCovers,
    fetchCovers,
    createCover,
    getCoverDetail,
    deleteCover,
    downloadCover,
    updateCoverProgress,
    setCurrentCover,
    resetPagination
  }
})
