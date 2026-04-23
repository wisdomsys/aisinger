<template>
  <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
    <div
      v-for="engine in engines"
      :key="engine.type"
      class="engine-card glass-card p-6 border-2 transition-all duration-300"
      :class="modelValue === engine.type ? 'selected border-primary-500' : 'border-dark-700 hover:border-dark-500'"
      @click="selectEngine(engine.type)"
    >
      <div class="flex flex-col items-center text-center">
        <div
          class="w-16 h-16 rounded-2xl flex items-center justify-center mb-4"
          :class="engine.bgClass"
        >
          <el-icon :size="32" class="text-white">
            <component :is="engine.icon" />
          </el-icon>
        </div>
        <h3 class="text-lg font-bold text-dark-100 mb-2">{{ engine.label }}</h3>
        <p class="text-sm text-dark-400 leading-relaxed">{{ engine.description }}</p>
        <div v-if="modelValue === engine.type" class="mt-4">
          <el-tag type="primary" effect="dark" round>已选择</el-tag>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { MagicStick, Microphone, Connection } from '@element-plus/icons-vue'
import { ENGINE_TYPES, ENGINE_LABELS, ENGINE_DESCRIPTIONS } from '@/utils/constants'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue'])

const engines = [
  {
    type: ENGINE_TYPES.AI_COVER_GEN,
    label: ENGINE_LABELS[ENGINE_TYPES.AI_COVER_GEN],
    description: ENGINE_DESCRIPTIONS[ENGINE_TYPES.AI_COVER_GEN],
    icon: MagicStick,
    bgClass: 'bg-gradient-to-br from-purple-600 to-pink-500'
  },
  {
    type: ENGINE_TYPES.RVC,
    label: ENGINE_LABELS[ENGINE_TYPES.RVC],
    description: ENGINE_DESCRIPTIONS[ENGINE_TYPES.RVC],
    icon: Microphone,
    bgClass: 'bg-gradient-to-br from-blue-600 to-cyan-500'
  },
  {
    type: ENGINE_TYPES.OPENVOICE,
    label: ENGINE_LABELS[ENGINE_TYPES.OPENVOICE],
    description: ENGINE_DESCRIPTIONS[ENGINE_TYPES.OPENVOICE],
    icon: Connection,
    bgClass: 'bg-gradient-to-br from-green-600 to-emerald-500'
  }
]

function selectEngine(type) {
  emit('update:modelValue', type)
}
</script>
