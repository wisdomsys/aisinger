<template>
  <div class="h-screen flex flex-col bg-dark-900">
    <AppHeader @toggle-sidebar="toggleSidebar" />
    <div class="flex flex-1 overflow-hidden">
      <AppSidebar :collapsed="sidebarCollapsed" />
      <main class="flex-1 overflow-y-auto p-6">
        <transition name="fade" mode="out-in">
          <router-view />
        </transition>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import AppHeader from './AppHeader.vue'
import AppSidebar from './AppSidebar.vue'
import { useWebSocket } from '@/composables/useWebSocket'
import { useCoverStore } from '@/stores/cover'

const sidebarCollapsed = ref(false)

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

function handleResize() {
  if (window.innerWidth < 768) {
    sidebarCollapsed.value = true
  }
}

onMounted(() => {
  handleResize()
  window.addEventListener('resize', handleResize)

  const { connect } = useWebSocket()
  connect()
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>
