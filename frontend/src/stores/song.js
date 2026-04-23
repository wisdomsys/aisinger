import { defineStore } from 'pinia'
import { ref } from 'vue'
import { songsApi } from '@/api/songs'

export const useSongStore = defineStore('song', () => {
  const songs = ref([])
  const currentSong = ref(null)
  const loading = ref(false)
  const pagination = ref({
    page: 1,
    pageSize: 12,
    total: 0
  })

  async function fetchSongs(params = {}) {
    loading.value = true
    try {
      const res = await songsApi.getSongs({
        page: pagination.value.page,
        page_size: pagination.value.pageSize,
        ...params
      })
      songs.value = res.data.items || res.data
      pagination.value.total = res.data.total || songs.value.length
      return res.data
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  async function uploadSong(file, metadata = {}) {
    loading.value = true
    try {
      const res = await songsApi.uploadSong(file, metadata)
      songs.value.unshift(res.data)
      pagination.value.total += 1
      return res.data
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  async function deleteSong(songId) {
    try {
      await songsApi.deleteSong(songId)
      songs.value = songs.value.filter(s => s.id !== songId)
      pagination.value.total -= 1
    } catch (error) {
      throw error
    }
  }

  async function getSongDetail(songId) {
    loading.value = true
    try {
      const res = await songsApi.getSongDetail(songId)
      currentSong.value = res.data
      return res.data
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  function setCurrentSong(song) {
    currentSong.value = song
  }

  function resetPagination() {
    pagination.value = { page: 1, pageSize: 12, total: 0 }
  }

  return {
    songs,
    currentSong,
    loading,
    pagination,
    fetchSongs,
    uploadSong,
    deleteSong,
    getSongDetail,
    setCurrentSong,
    resetPagination
  }
})
