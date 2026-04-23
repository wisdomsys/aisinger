import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { ALLOWED_AUDIO_TYPES, MAX_FILE_SIZE } from '@/utils/constants'
import { formatFileSize } from '@/utils/format'

export function useUpload(options = {}) {
  const {
    maxSize = MAX_FILE_SIZE,
    allowedTypes = ALLOWED_AUDIO_TYPES,
    multiple = false
  } = options

  const files = ref([])
  const uploading = ref(false)
  const uploadProgress = ref(0)
  const dragOver = ref(false)
  const errors = ref([])

  const hasFiles = computed(() => files.value.length > 0)

  function validateFile(file) {
    const errs = []

    if (!allowedTypes.includes(file.type)) {
      errs.push(`不支持的文件格式: ${file.type || '未知'}，请上传音频文件`)
    }

    if (file.size > maxSize) {
      errs.push(`文件大小超出限制，最大支持 ${formatFileSize(maxSize)}`)
    }

    return errs
  }

  function addFiles(newFiles) {
    errors.value = []
    const fileArray = Array.from(newFiles)

    if (!multiple && fileArray.length > 1) {
      errors.value.push('只能上传一个文件')
      return false
    }

    const validFiles = []
    for (const file of fileArray) {
      const fileErrors = validateFile(file)
      if (fileErrors.length > 0) {
        errors.value.push(...fileErrors)
      } else {
        validFiles.push(file)
      }
    }

    if (validFiles.length > 0) {
      if (multiple) {
        files.value.push(...validFiles)
      } else {
        files.value = [validFiles[0]]
      }
      return true
    }

    if (errors.value.length > 0) {
      ElMessage.error(errors.value[0])
    }
    return false
  }

  function removeFile(index) {
    files.value.splice(index, 1)
  }

  function clearFiles() {
    files.value = []
    errors.value = []
    uploadProgress.value = 0
  }

  function handleDragEnter(e) {
    e.preventDefault()
    dragOver.value = true
  }

  function handleDragOver(e) {
    e.preventDefault()
    dragOver.value = true
  }

  function handleDragLeave(e) {
    e.preventDefault()
    dragOver.value = false
  }

  function handleDrop(e) {
    e.preventDefault()
    dragOver.value = false
    const droppedFiles = e.dataTransfer.files
    if (droppedFiles.length > 0) {
      addFiles(droppedFiles)
    }
  }

  function handleFileInput(e) {
    const selectedFiles = e.target.files
    if (selectedFiles.length > 0) {
      addFiles(selectedFiles)
    }
    e.target.value = ''
  }

  async function upload(uploadFn) {
    if (files.value.length === 0) {
      ElMessage.warning('请先选择文件')
      return null
    }

    uploading.value = true
    uploadProgress.value = 0

    try {
      const result = await uploadFn(files.value, (progressEvent) => {
        if (progressEvent.total) {
          uploadProgress.value = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          )
        }
      })
      ElMessage.success('上传成功')
      return result
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '上传失败')
      throw error
    } finally {
      uploading.value = false
    }
  }

  return {
    files,
    uploading,
    uploadProgress,
    dragOver,
    errors,
    hasFiles,
    addFiles,
    removeFile,
    clearFiles,
    handleDragEnter,
    handleDragOver,
    handleDragLeave,
    handleDrop,
    handleFileInput,
    upload
  }
}
