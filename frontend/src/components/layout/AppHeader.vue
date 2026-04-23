<template>
  <div class="h-16 bg-dark-800 border-b border-dark-700 flex items-center justify-between px-6">
    <div class="flex items-center gap-4">
      <el-button
        v-if="isMobile"
        :icon="Fold"
        text
        @click="$emit('toggle-sidebar')"
        class="text-dark-300 hover:text-dark-100"
      />
      <div class="flex items-center gap-2">
        <el-icon :size="24" class="text-primary-400">
          <Headset />
        </el-icon>
        <span class="text-lg font-bold gradient-text">AICoverHub</span>
      </div>
    </div>

    <div class="flex items-center gap-4">
      <el-badge :value="processingCount" :hidden="processingCount === 0" type="warning">
        <el-button :icon="Loading" text circle class="text-dark-300 hover:text-dark-100" />
      </el-badge>

      <el-dropdown trigger="click" @command="handleCommand">
        <div class="flex items-center gap-2 cursor-pointer hover:text-primary-400 transition-colors">
          <el-avatar :size="32" class="bg-primary-600">
            {{ authStore.username?.charAt(0)?.toUpperCase() || 'U' }}
          </el-avatar>
          <span class="text-sm text-dark-200 hidden sm:inline">{{ authStore.username }}</span>
          <el-icon class="text-dark-400"><ArrowDown /></el-icon>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="profile">
              <el-icon><User /></el-icon>个人中心
            </el-dropdown-item>
            <el-dropdown-item divided command="logout">
              <el-icon><SwitchButton /></el-icon>退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useCoverStore } from '@/stores/cover'
import { TASK_STATUS } from '@/utils/constants'
import {
  Headset,
  Fold,
  Loading,
  ArrowDown,
  User,
  SwitchButton
} from '@element-plus/icons-vue'

defineEmits(['toggle-sidebar'])

const router = useRouter()
const authStore = useAuthStore()
const coverStore = useCoverStore()

const isMobile = computed(() => window.innerWidth < 768)

const processingCount = computed(() => coverStore.processingCovers.length)

function handleCommand(command) {
  if (command === 'profile') {
    router.push({ name: 'Profile' })
  } else if (command === 'logout') {
    authStore.logout()
  }
}
</script>
