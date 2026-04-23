<template>
  <el-card class="cover-card glass-card border-0 hover:border-primary-500/50 transition-all duration-300" shadow="hover">
    <div class="flex items-start gap-4">
      <div
        class="w-16 h-16 rounded-lg flex items-center justify-center flex-shrink-0"
        :class="engineBgClass"
      >
        <el-icon :size="28" class="text-white">
          <component :is="engineIcon" />
        </el-icon>
      </div>
      <div class="flex-1 min-w-0">
        <h3 class="text-sm font-semibold text-dark-100 truncate">{{ cover.title || '未命名翻唱' }}</h3>
        <p class="text-xs text-dark-400 mt-1 truncate">
          原曲: {{ cover.original_song_title || '未知' }}
        </p>
        <div class="flex items-center gap-2 mt-2">
          <el-tag :type="statusType" size="small" effect="dark">
            {{ statusLabel }}
          </el-tag>
          <el-tag size="small" effect="plain" class="border-dark-600 text-dark-400">
            {{ engineLabel }}
          </el-tag>
        </div>
      </div>
    </div>

    <div v-if="cover.status === 'processing'" class="mt-3">
      <ProgressBar
        :percent="cover.progress || 0"
        :status="cover.status"
        :message="cover.message"
        label="生成进度"
      />
    </div>

    <div class="flex items-center justify-end gap-2 mt-3 pt-3 border-t border-dark-700">
      <el-button
        v-if="cover.status === 'completed'"
        type="primary"
        size="small"
        @click="$emit('play')"
      >
        <el-icon><VideoPlay /></el-icon> 播放
      </el-button>
      <el-button
        v-if="cover.status === 'completed'"
        size="small"
        @click="$emit('download')"
      >
        <el-icon><Download /></el-icon> 下载
      </el-button>
      <el-button
        v-if="cover.status === 'processing'"
        size="small"
        type="warning"
        plain
        @click="$emit('cancel')"
      >
        取消
      </el-button>
      <el-button
        text
        size="small"
        class="text-dark-400"
        @click="$emit('detail')"
      >
        <el-icon><View /></el-icon>
      </el-button>
      <el-popconfirm title="确定要删除这个翻唱吗？" @confirm="$emit('delete')">
        <template #reference>
          <el-button text size="small" class="text-dark-400 hover:text-red-400">
            <el-icon><Delete /></el-icon>
          </el-button>
        </template>
      </el-popconfirm>
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'
import { VideoPlay, Download, View, Delete, MagicStick, Microphone, Connection } from '@element-plus/icons-vue'
import ProgressBar from '@/components/common/ProgressBar.vue'
import { ENGINE_TYPES, ENGINE_LABELS, TASK_STATUS, TASK_STATUS_LABELS, TASK_STATUS_TYPES } from '@/utils/constants'

const props = defineProps({
  cover: {
    type: Object,
    required: true
  }
})

defineEmits(['play', 'download', 'detail', 'delete', 'cancel'])

const engineLabel = computed(() => ENGINE_LABELS[props.cover.engine_type] || props.cover.engine_type)

const statusLabel = computed(() => TASK_STATUS_LABELS[props.cover.status] || props.cover.status)

const statusType = computed(() => TASK_STATUS_TYPES[props.cover.status] || 'info')

const engineIcon = computed(() => {
  switch (props.cover.engine_type) {
    case ENGINE_TYPES.AI_COVER_GEN: return MagicStick
    case ENGINE_TYPES.RVC: return Microphone
    case ENGINE_TYPES.OPENVOICE: return Connection
    default: return MagicStick
  }
})

const engineBgClass = computed(() => {
  switch (props.cover.engine_type) {
    case ENGINE_TYPES.AI_COVER_GEN: return 'bg-gradient-to-br from-purple-600 to-pink-500'
    case ENGINE_TYPES.RVC: return 'bg-gradient-to-br from-blue-600 to-cyan-500'
    case ENGINE_TYPES.OPENVOICE: return 'bg-gradient-to-br from-green-600 to-emerald-500'
    default: return 'bg-gradient-to-br from-primary-600 to-primary-400'
  }
})
</script>
