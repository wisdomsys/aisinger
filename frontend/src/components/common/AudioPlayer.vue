<template>
  <div class="audio-player glass-card p-4">
    <div class="flex items-center gap-4 mb-3">
      <el-button
        :icon="isPlaying ? VideoPause : VideoPlay"
        circle
        type="primary"
        @click="togglePlay"
        :loading="loading"
      />
      <div class="flex-1">
        <div class="text-sm font-medium text-dark-100 truncate">{{ title || '未命名音频' }}</div>
        <div v-if="artist" class="text-xs text-dark-400">{{ artist }}</div>
      </div>
      <span class="text-xs text-dark-400 font-mono">
        {{ formatDuration(currentTime) }} / {{ formatDuration(duration) }}
      </span>
    </div>

    <div
      class="audio-waveform mb-3 cursor-pointer"
      :class="{ playing: isPlaying }"
      ref="waveformRef"
      @click="seekWaveform"
    >
      <div
        v-for="(height, index) in waveformBars"
        :key="index"
        class="bar"
        :style="{
          height: `${height * 100}%`,
          opacity: index / waveformBars.length < progress ? 1 : 0.4
        }"
      ></div>
    </div>

    <el-slider
      v-model="progressPercent"
      :min="0"
      :max="100"
      :step="0.1"
      :show-tooltip="false"
      @input="handleSliderInput"
      class="w-full"
    />

    <div class="flex items-center justify-between mt-2">
      <div class="flex items-center gap-2">
        <el-button :icon="Mute" text size="small" @click="toggleMute" class="text-dark-400" />
        <el-slider
          v-model="volume"
          :min="0"
          :max="100"
          :step="1"
          :show-tooltip="false"
          class="w-24"
          @input="handleVolumeChange"
        />
      </div>
      <div class="flex items-center gap-2">
        <el-button
          v-if="downloadUrl"
          :icon="Download"
          text
          size="small"
          class="text-dark-400"
          @click="$emit('download')"
        />
        <el-button
          :icon="isPlaying ? 'el-icon-video-pause' : 'el-icon-video-play'"
          text
          size="small"
          class="text-dark-400"
        >
          {{ playbackRate }}x
        </el-button>
      </div>
    </div>

    <audio
      ref="audioRef"
      :src="src"
      @timeupdate="onTimeUpdate"
      @loadedmetadata="onLoadedMetadata"
      @ended="onEnded"
      @error="onError"
      preload="metadata"
    ></audio>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted, computed } from 'vue'
import { VideoPlay, VideoPause, Mute, Download } from '@element-plus/icons-vue'
import { formatDuration, generateWaveformBars } from '@/utils/format'

const props = defineProps({
  src: {
    type: String,
    default: ''
  },
  title: {
    type: String,
    default: ''
  },
  artist: {
    type: String,
    default: ''
  },
  downloadUrl: {
    type: String,
    default: ''
  },
  autoplay: {
    type: Boolean,
    default: false
  }
})

defineEmits(['download'])

const audioRef = ref(null)
const waveformRef = ref(null)
const isPlaying = ref(false)
const loading = ref(false)
const currentTime = ref(0)
const duration = ref(0)
const volume = ref(80)
const isMuted = ref(false)
const waveformBars = ref(generateWaveformBars(50))
const isSeeking = ref(false)

const progress = computed(() => {
  if (duration.value === 0) return 0
  return currentTime.value / duration.value
})

const progressPercent = computed({
  get: () => progress.value * 100,
  set: () => {}
})

const playbackRate = ref(1)

function togglePlay() {
  if (!audioRef.value) return
  if (isPlaying.value) {
    audioRef.value.pause()
  } else {
    loading.value = true
    audioRef.value.play().catch(() => {
      loading.value = false
    })
  }
}

function onTimeUpdate() {
  if (!isSeeking.value && audioRef.value) {
    currentTime.value = audioRef.value.currentTime
  }
}

function onLoadedMetadata() {
  if (audioRef.value) {
    duration.value = audioRef.value.duration
    loading.value = false
  }
}

function onEnded() {
  isPlaying.value = false
  loading.value = false
}

function onError() {
  loading.value = false
}

function handleSliderInput(val) {
  if (!audioRef.value || duration.value === 0) return
  isSeeking.value = true
  const newTime = (val / 100) * duration.value
  currentTime.value = newTime
  audioRef.value.currentTime = newTime
  setTimeout(() => {
    isSeeking.value = false
  }, 100)
}

function seekWaveform(e) {
  if (!waveformRef.value || !audioRef.value || duration.value === 0) return
  const rect = waveformRef.value.getBoundingClientRect()
  const x = e.clientX - rect.left
  const percent = x / rect.width
  audioRef.value.currentTime = percent * duration.value
}

function toggleMute() {
  if (!audioRef.value) return
  isMuted.value = !isMuted.value
  audioRef.value.muted = isMuted.value
}

function handleVolumeChange(val) {
  if (!audioRef.value) return
  audioRef.value.volume = val / 100
  if (val === 0) {
    isMuted.value = true
    audioRef.value.muted = true
  } else if (isMuted.value) {
    isMuted.value = false
    audioRef.value.muted = false
  }
}

watch(() => props.src, (newSrc) => {
  if (newSrc && audioRef.value) {
    isPlaying.value = false
    currentTime.value = 0
    duration.value = 0
    waveformBars.value = generateWaveformBars(50)
    if (props.autoplay) {
      loading.value = true
      audioRef.value.play().catch(() => {
        loading.value = false
      })
    }
  }
})

onMounted(() => {
  if (audioRef.value) {
    audioRef.value.volume = volume.value / 100
  }
})

onUnmounted(() => {
  if (audioRef.value) {
    audioRef.value.pause()
    audioRef.value.src = ''
  }
})
</script>
