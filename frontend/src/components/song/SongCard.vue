<template>
  <el-card class="song-card glass-card border-0 cursor-pointer hover:border-primary-500/50 transition-all duration-300" shadow="hover" @click="$emit('click')">
    <div class="flex items-start gap-4">
      <div class="w-16 h-16 rounded-lg bg-gradient-to-br from-primary-600 to-primary-400 flex items-center justify-center flex-shrink-0">
        <el-icon :size="28" class="text-white"><Headset /></el-icon>
      </div>
      <div class="flex-1 min-w-0">
        <h3 class="text-sm font-semibold text-dark-100 truncate">{{ song.title || '未命名歌曲' }}</h3>
        <p class="text-xs text-dark-400 mt-1 truncate">{{ song.artist || '未知歌手' }}</p>
        <div class="flex items-center gap-3 mt-2">
          <span class="text-xs text-dark-500">
            <el-icon><Clock /></el-icon> {{ formatDuration(song.duration) }}
          </span>
          <span class="text-xs text-dark-500">
            <el-icon><Calendar /></el-icon> {{ formatRelativeTime(song.created_at) }}
          </span>
        </div>
      </div>
    </div>

    <div class="flex items-center justify-end gap-2 mt-3 pt-3 border-t border-dark-700">
      <el-button type="primary" size="small" @click.stop="$emit('use-for-cover')">
        <el-icon><MagicStick /></el-icon> 制作翻唱
      </el-button>
      <el-button text size="small" class="text-dark-400" @click.stop="$emit('play')">
        <el-icon><VideoPlay /></el-icon>
      </el-button>
      <el-popconfirm title="确定要删除这首歌曲吗？" @confirm="$emit('delete')">
        <template #reference>
          <el-button text size="small" class="text-dark-400 hover:text-red-400" @click.stop>
            <el-icon><Delete /></el-icon>
          </el-button>
        </template>
      </el-popconfirm>
    </div>
  </el-card>
</template>

<script setup>
import { Headset, Clock, Calendar, MagicStick, VideoPlay, Delete } from '@element-plus/icons-vue'
import { formatDuration, formatRelativeTime } from '@/utils/format'

defineProps({
  song: {
    type: Object,
    required: true
  }
})

defineEmits(['click', 'use-for-cover', 'play', 'delete'])
</script>
