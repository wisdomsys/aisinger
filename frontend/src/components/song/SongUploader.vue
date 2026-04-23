<template>
  <div class="song-uploader space-y-4">
    <FileDropZone
      ref="dropZoneRef"
      :multiple="false"
      hint="支持 MP3、WAV、FLAC、OGG 格式，最大 100MB"
      @click="dropZoneRef?.triggerFileInput()"
    />

    <div v-if="dropZoneRef?.hasFiles" class="space-y-3">
      <el-divider content-position="left">歌曲信息</el-divider>

      <el-form :model="metadata" label-width="80px" label-position="top">
        <el-form-item label="歌曲名称">
          <el-input
            v-model="metadata.title"
            placeholder="请输入歌曲名称"
            clearable
          />
        </el-form-item>

        <el-form-item label="歌手名称">
          <el-input
            v-model="metadata.artist"
            placeholder="请输入歌手名称"
            clearable
          />
        </el-form-item>
      </el-form>

      <el-button
        type="primary"
        :loading="dropZoneRef?.uploading"
        :disabled="!dropZoneRef?.hasFiles"
        class="w-full"
        @click="handleUpload"
      >
        <el-icon v-if="!dropZoneRef?.uploading"><Upload /></el-icon>
        {{ dropZoneRef?.uploading ? `上传中 ${dropZoneRef?.uploadProgress}%` : '开始上传' }}
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import FileDropZone from '@/components/common/FileDropZone.vue'
import { Upload } from '@element-plus/icons-vue'
import { songsApi } from '@/api/songs'

const emit = defineEmits(['upload-success'])

const dropZoneRef = ref(null)
const metadata = reactive({
  title: '',
  artist: ''
})

async function handleUpload() {
  if (!dropZoneRef.value) return

  const files = dropZoneRef.value.files
  if (files.length === 0) return

  if (files[0].name && !metadata.title) {
    const nameWithoutExt = files[0].name.replace(/\.[^/.]+$/, '')
    metadata.title = nameWithoutExt
  }

  try {
    const result = await dropZoneRef.value.upload((fileList, onProgress) => {
      return songsApi.uploadSong(fileList[0], metadata)
    })
    emit('upload-success', result)
    metadata.title = ''
    metadata.artist = ''
    dropZoneRef.value.clearFiles()
  } catch (error) {
    console.error('Upload failed:', error)
  }
}
</script>
