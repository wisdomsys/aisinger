<template>
  <div
    class="file-drop-zone border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300"
    :class="[
      dragOver
        ? 'border-primary-400 bg-primary-500/10'
        : 'border-dark-600 hover:border-dark-500 bg-dark-800/50',
      disabled ? 'opacity-50 pointer-events-none' : ''
    ]"
    @dragenter="onDragEnter"
    @dragover="onDragOver"
    @dragleave="onDragLeave"
    @drop="onDrop"
    @click="triggerFileInput"
  >
    <input
      ref="fileInputRef"
      type="file"
      :accept="acceptTypes"
      :multiple="multiple"
      class="hidden"
      @change="onFileInputChange"
    />

    <div v-if="!hasFiles" class="flex flex-col items-center gap-3">
      <el-icon :size="48" class="text-dark-500">
        <UploadFilled />
      </el-icon>
      <div>
        <p class="text-dark-200 font-medium">拖拽文件到此处，或点击上传</p>
        <p class="text-dark-500 text-sm mt-1">{{ hint }}</p>
      </div>
    </div>

    <div v-else class="space-y-2">
      <div
        v-for="(file, index) in files"
        :key="index"
        class="flex items-center gap-3 bg-dark-700/50 rounded-lg px-4 py-2"
      >
        <el-icon class="text-primary-400"><Document /></el-icon>
        <div class="flex-1 text-left min-w-0">
          <p class="text-sm text-dark-200 truncate">{{ file.name }}</p>
          <p class="text-xs text-dark-500">{{ formatFileSize(file.size) }}</p>
        </div>
        <el-button
          :icon="Delete"
          text
          size="small"
          circle
          class="text-dark-400 hover:text-red-400"
          @click.stop="removeFile(index)"
        />
      </div>

      <div v-if="uploading" class="mt-3">
        <el-progress :percentage="uploadProgress" :stroke-width="6" />
        <p class="text-xs text-dark-400 mt-1">上传中...</p>
      </div>

      <el-button
        v-if="!uploading"
        text
        type="primary"
        size="small"
        @click.stop="triggerFileInput"
      >
        重新选择
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { UploadFilled, Document, Delete } from '@element-plus/icons-vue'
import { useUpload } from '@/composables/useUpload'
import { formatFileSize } from '@/utils/format'
import { ALLOWED_AUDIO_TYPES } from '@/utils/constants'

const props = defineProps({
  acceptTypes: {
    type: String,
    default: 'audio/*'
  },
  multiple: {
    type: Boolean,
    default: false
  },
  hint: {
    type: String,
    default: '支持 MP3、WAV、FLAC、OGG 格式，最大 100MB'
  },
  disabled: {
    type: Boolean,
    default: false
  },
  maxSize: {
    type: Number,
    default: 100 * 1024 * 1024
  }
})

const fileInputRef = ref(null)

const {
  files,
  uploading,
  uploadProgress,
  dragOver,
  hasFiles,
  addFiles,
  removeFile,
  clearFiles,
  handleDragEnter: onDragEnter,
  handleDragOver: onDragOver,
  handleDragLeave: onDragLeave,
  handleDrop: onDrop,
  handleFileInput: onFileInputChange,
  upload
} = useUpload({
  maxSize: props.maxSize,
  allowedTypes: ALLOWED_AUDIO_TYPES,
  multiple: props.multiple
})

function triggerFileInput() {
  fileInputRef.value?.click()
}

defineExpose({
  files,
  uploading,
  uploadProgress,
  hasFiles,
  addFiles,
  removeFile,
  clearFiles,
  upload
})
</script>
