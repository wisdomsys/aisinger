<template>
  <div class="progress-bar">
    <div class="flex items-center justify-between mb-1">
      <span class="text-xs text-dark-400">{{ label }}</span>
      <span class="text-xs text-dark-300 font-mono">{{ percent }}%</span>
    </div>
    <div class="w-full h-2 bg-dark-700 rounded-full overflow-hidden">
      <div
        class="h-full rounded-full transition-all duration-500 ease-out"
        :class="statusClass"
        :style="{ width: `${percent}%` }"
      ></div>
    </div>
    <div v-if="message" class="text-xs text-dark-400 mt-1 truncate">
      {{ message }}
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { TASK_STATUS } from '@/utils/constants'

const props = defineProps({
  percent: {
    type: Number,
    default: 0
  },
  status: {
    type: String,
    default: TASK_STATUS.PROCESSING
  },
  label: {
    type: String,
    default: '处理进度'
  },
  message: {
    type: String,
    default: ''
  }
})

const statusClass = computed(() => {
  switch (props.status) {
    case TASK_STATUS.COMPLETED:
      return 'bg-green-500'
    case TASK_STATUS.FAILED:
      return 'bg-red-500'
    case TASK_STATUS.CANCELLED:
      return 'bg-gray-500'
    case TASK_STATUS.PROCESSING:
      return 'bg-primary-500'
    case TASK_STATUS.PENDING:
      return 'bg-yellow-500'
    default:
      return 'bg-primary-500'
  }
})
</script>
