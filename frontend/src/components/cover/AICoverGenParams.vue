<template>
  <el-form :model="params" label-position="top" class="space-y-4">
    <el-form-item label="音色模型">
      <el-select v-model="params.voice_model" placeholder="请选择AI预设音色" class="w-full" filterable>
        <el-option
          v-for="model in voiceModels"
          :key="model.value"
          :label="model.label"
          :value="model.value"
        />
      </el-select>
    </el-form-item>

    <el-form-item label="音高微调 (Pitch Change)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.pitch_change"
          :min="-3"
          :max="3"
          :step="1"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">半音为单位，正值为升调，负值为降调</p>
    </el-form-item>

    <el-form-item label="整体音高偏移 (Pitch Change All)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.pitch_change_all"
          :min="-12"
          :max="12"
          :step="1"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">整体升降调，范围更大</p>
    </el-form-item>

    <el-form-item label="特征搜索比例 (Index Rate)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.index_rate"
          :min="0"
          :max="1"
          :step="0.05"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">控制音色相似度，值越高越接近目标音色</p>
    </el-form-item>

    <el-form-item label="F0提取方法">
      <el-select v-model="params.f0_method" placeholder="请选择F0提取方法" class="w-full">
        <el-option
          v-for="method in f0Methods"
          :key="method.value"
          :label="method.label"
          :value="method.value"
        />
      </el-select>
    </el-form-item>

    <el-divider content-position="left">混响设置</el-divider>

    <el-form-item label="混响强度">
      <el-slider
        v-model="params.reverb_strength"
        :min="0"
        :max="1"
        :step="0.05"
        show-input
        :show-input-controls="false"
        input-size="small"
      />
    </el-form-item>

    <el-form-item label="混响房间大小">
      <el-slider
        v-model="params.reverb_room_size"
        :min="0"
        :max="1"
        :step="0.05"
        show-input
        :show-input-controls="false"
        input-size="small"
      />
    </el-form-item>

    <el-divider content-position="left">音量控制</el-divider>

    <el-form-item label="人声音量">
      <el-slider
        v-model="params.vocal_volume"
        :min="0"
        :max="2"
        :step="0.1"
        show-input
        :show-input-controls="false"
        input-size="small"
      />
    </el-form-item>

    <el-form-item label="伴奏音量">
      <el-slider
        v-model="params.instrumental_volume"
        :min="0"
        :max="2"
        :step="0.1"
        show-input
        :show-input-controls="false"
        input-size="small"
      />
    </el-form-item>
  </el-form>
</template>

<script setup>
import { reactive, watch } from 'vue'
import { F0_METHODS } from '@/utils/constants'

const props = defineProps({
  modelValue: {
    type: Object,
    default: () => ({})
  },
  voiceModels: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['update:modelValue'])

const f0Methods = F0_METHODS

const params = reactive({
  voice_model: '',
  pitch_change: 0,
  pitch_change_all: 0,
  index_rate: 0.75,
  f0_method: 'rmvpe',
  reverb_strength: 0.3,
  reverb_room_size: 0.4,
  vocal_volume: 1.0,
  instrumental_volume: 1.0,
  ...props.modelValue
})

watch(params, (newVal) => {
  emit('update:modelValue', { ...newVal })
}, { deep: true })

watch(() => props.modelValue, (newVal) => {
  Object.assign(params, newVal)
}, { deep: true })
</script>
