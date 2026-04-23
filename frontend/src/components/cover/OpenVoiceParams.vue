<template>
  <el-form :model="params" label-position="top" class="space-y-4">
    <el-form-item label="参考音频">
      <FileDropZone
        ref="refAudioDropZone"
        :multiple="false"
        hint="上传一段包含目标音色的音频片段（建议5-15秒）"
      />
      <p class="text-xs text-dark-500 mt-2">
        参考音频的质量直接影响音色克隆效果，请使用清晰、无背景噪音的音频
      </p>
    </el-form-item>

    <el-form-item label="目标语言">
      <el-select v-model="params.target_language" placeholder="请选择目标语言" class="w-full">
        <el-option
          v-for="lang in targetLanguages"
          :key="lang.value"
          :label="lang.label"
          :value="lang.value"
        />
      </el-select>
      <p class="text-xs text-dark-500 mt-1">选择翻唱的目标语言</p>
    </el-form-item>

    <el-form-item label="语速 (Speed)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.speed"
          :min="0.5"
          :max="2"
          :step="0.05"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">调整生成音频的语速</p>
    </el-form-item>

    <el-form-item label="风格控制 (Tau)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.tau"
          :min="0"
          :max="1"
          :step="0.05"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">
        控制生成音频与参考音频的风格相似度，值越高越接近参考音频风格
      </p>
    </el-form-item>

    <el-form-item label="情感强度">
      <el-slider
        v-model="params.emotion_strength"
        :min="0"
        :max="1"
        :step="0.05"
        show-input
        :show-input-controls="false"
        input-size="small"
      />
      <p class="text-xs text-dark-500 mt-1">控制情感表达的强度</p>
    </el-form-item>

    <el-form-item label="音色稳定性">
      <el-slider
        v-model="params.tone_stability"
        :min="0"
        :max="1"
        :step="0.05"
        show-input
        :show-input-controls="false"
        input-size="small"
      />
      <p class="text-xs text-dark-500 mt-1">值越高音色越稳定，但可能降低表现力</p>
    </el-form-item>
  </el-form>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import FileDropZone from '@/components/common/FileDropZone.vue'
import { TARGET_LANGUAGES } from '@/utils/constants'

const props = defineProps({
  modelValue: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['update:modelValue'])

const refAudioDropZone = ref(null)
const targetLanguages = TARGET_LANGUAGES

const params = reactive({
  reference_audio: null,
  target_language: 'ZH',
  speed: 1.0,
  tau: 0.5,
  emotion_strength: 0.5,
  tone_stability: 0.5,
  ...props.modelValue
})

watch(params, (newVal) => {
  if (refAudioDropZone.value?.files?.length > 0) {
    newVal.reference_audio = refAudioDropZone.value.files[0]
  }
  emit('update:modelValue', { ...newVal })
}, { deep: true })

watch(() => props.modelValue, (newVal) => {
  Object.assign(params, newVal)
}, { deep: true })

defineExpose({
  refAudioDropZone
})
</script>
