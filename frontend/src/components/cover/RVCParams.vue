<template>
  <el-form :model="params" label-position="top" class="space-y-4">
    <el-form-item label="RVC音色模型">
      <el-select v-model="params.rvc_model" placeholder="请选择已训练的音色模型" class="w-full" filterable>
        <el-option
          v-for="model in rvcModels"
          :key="model.id || model.value"
          :label="model.name || model.label"
          :value="model.id || model.value"
        />
      </el-select>
      <div class="flex items-center justify-between mt-2">
        <p class="text-xs text-dark-500">选择您训练好的音色模型</p>
        <el-button text type="primary" size="small" @click="$emit('upload-model')">
          <el-icon><Upload /></el-icon> 上传模型
        </el-button>
      </div>
    </el-form-item>

    <el-form-item label="音高偏移 (F0 Up Key)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.f0_up_key"
          :min="-12"
          :max="12"
          :step="1"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">半音为单位，正值为升调，负值为降调</p>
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
      <p class="text-xs text-dark-500 mt-1">推荐使用RMVPE获得最佳效果</p>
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
      <p class="text-xs text-dark-500 mt-1">控制音色特征搜索强度</p>
    </el-form-item>

    <el-form-item label="滤波半径 (Filter Radius)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.filter_radius"
          :min="0"
          :max="7"
          :step="1"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">值越大音色越平滑但可能丢失细节</p>
    </el-form-item>

    <el-form-item label="RMS混合比例 (RMS Mix Rate)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.rms_mix_rate"
          :min="0"
          :max="1"
          :step="0.05"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">调节输出音量与原始音量的混合比例</p>
    </el-form-item>

    <el-form-item label="保护清辅音 (Protect)">
      <div class="flex items-center gap-4">
        <el-slider
          v-model="params.protect"
          :min="0"
          :max="0.5"
          :step="0.05"
          show-input
          :show-input-controls="false"
          input-size="small"
          class="flex-1"
        />
      </div>
      <p class="text-xs text-dark-500 mt-1">保护呼吸声和清辅音不被过度处理</p>
    </el-form-item>
  </el-form>
</template>

<script setup>
import { reactive, watch } from 'vue'
import { Upload } from '@element-plus/icons-vue'
import { F0_METHODS } from '@/utils/constants'

const props = defineProps({
  modelValue: {
    type: Object,
    default: () => ({})
  },
  rvcModels: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['update:modelValue', 'upload-model'])

const f0Methods = F0_METHODS

const params = reactive({
  rvc_model: '',
  f0_up_key: 0,
  f0_method: 'rmvpe',
  index_rate: 0.75,
  filter_radius: 3,
  rms_mix_rate: 0.25,
  protect: 0.33,
  ...props.modelValue
})

watch(params, (newVal) => {
  emit('update:modelValue', { ...newVal })
}, { deep: true })

watch(() => props.modelValue, (newVal) => {
  Object.assign(params, newVal)
}, { deep: true })
</script>
