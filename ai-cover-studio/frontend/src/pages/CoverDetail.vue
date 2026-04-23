<template>
  <div class="cover-detail-page page-container" v-loading="loading">
    <template v-if="cover">
      <div class="detail-header">
        <el-button text @click="$router.back()">
          <el-icon><ArrowLeft /></el-icon>返回
        </el-button>
      </div>

      <el-row :gutter="32">
        <!-- 左侧：播放器 -->
        <el-col :span="10">
          <div class="player-card card">
            <div class="cover-art">
              <el-image :src="cover.cover_image" fit="cover" v-if="cover.cover_image">
                <template #error>
                  <div class="art-placeholder gradient-bg">
                    <el-icon :size="64"><Headset /></el-icon>
                  </div>
                </template>
              </el-image>
              <div v-else class="art-placeholder gradient-bg">
                <el-icon :size="64"><Headset /></el-icon>
              </div>
            </div>

            <!-- 音频播放器 -->
            <div v-if="cover.task_status === 'completed' && audioUrl" class="audio-section">
              <audio controls :src="audioUrl" class="audio-player" />
            </div>

            <!-- 处理中状态 -->
            <div v-else-if="cover.task_status === 'processing'" class="processing-section">
              <el-progress :percentage="cover.task_progress" :stroke-width="10" />
              <p>{{ cover.task_message || '正在处理中...' }}</p>
              <el-button text type="primary" @click="pollStatus">刷新状态</el-button>
            </div>

            <!-- 失败状态 -->
            <div v-else-if="cover.task_status === 'failed'" class="failed-section">
              <el-result icon="error" title="生成失败" :sub-title="cover.task_message">
                <template #extra>
                  <el-button type="primary" @click="$router.push('/create')">重新创建</el-button>
                </template>
              </el-result>
            </div>

            <!-- 等待中 -->
            <div v-else-if="cover.task_status === 'pending'" class="pending-section">
              <el-result icon="info" title="等待处理">
                <template #extra>
                  <el-button type="primary" @click="pollStatus">检查状态</el-button>
                </template>
              </el-result>
            </div>

            <!-- 操作按钮 -->
            <div class="action-buttons" v-if="cover.task_status === 'completed'">
              <el-button type="primary" @click="handleLike">
                <el-icon><Star /></el-icon>点赞 ({{ cover.like_count }})
              </el-button>
              <el-button @click="handleDownload">
                <el-icon><Download /></el-icon>下载
              </el-button>
            </div>
          </div>
        </el-col>

        <!-- 右侧：信息 -->
        <el-col :span="14">
          <div class="info-card card">
            <h1>{{ cover.title }}</h1>
            <div class="meta-row">
              <el-tag :class="`engine-tag-${cover.engine_type}`">
                {{ engineName }}
              </el-tag>
              <span class="meta-item">
                <el-icon><User /></el-icon> {{ cover.user_id?.substring(0, 8) }}...
              </span>
              <span class="meta-item">
                <el-icon><Clock /></el-icon> {{ formatDate(cover.created_at) }}
              </span>
              <span class="meta-item" v-if="cover.duration">
                <el-icon><Timer /></el-icon> {{ formatDuration(cover.duration) }}
              </span>
            </div>

            <el-divider />

            <div class="stats-row">
              <div class="stat-item">
                <span class="stat-value">{{ cover.play_count }}</span>
                <span class="stat-label">播放</span>
              </div>
              <div class="stat-item">
                <span class="stat-value">{{ cover.like_count }}</span>
                <span class="stat-label">点赞</span>
              </div>
            </div>

            <el-divider />

            <div class="params-section" v-if="engineParams">
              <h3>引擎参数</h3>
              <el-descriptions :column="2" border size="small">
                <el-descriptions-item
                  v-for="(value, key) in displayParams"
                  :key="key"
                  :label="paramLabels[key] || key"
                >
                  {{ value }}
                </el-descriptions-item>
              </el-descriptions>
            </div>

            <div class="tags-section" v-if="cover.tags">
              <h3>标签</h3>
              <el-tag v-for="tag in cover.tags.split(',')" :key="tag" style="margin-right: 8px">
                {{ tag.trim() }}
              </el-tag>
            </div>
          </div>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { coverApi } from '@/api'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft, Headset, Star, Download, User, Clock, Timer
} from '@element-plus/icons-vue'

const route = useRoute()
const loading = ref(true)
const cover = ref(null)
let pollTimer = null

const engineMap = { aicovergen: 'AICoverGen', rvc: 'RVC', openvoice: 'OpenVoice' }
const engineName = computed(() => engineMap[cover.value?.engine_type] || '')

const audioUrl = computed(() =>
  cover.value?.cover_audio_path ? `/${cover.value.cover_audio_path}` : ''
)

const engineParams = computed(() => {
  try { return cover.value?.engine_params ? JSON.parse(cover.value.engine_params) : null }
  catch { return null }
})

const displayParams = computed(() => {
  if (!engineParams.value) return {}
  const { output_format, ...rest } = engineParams.value
  return rest
})

const paramLabels = {
  voice_model: '音色模型', pitch_change: '音高变化', pitch_change_all: '整体变调',
  index_rate: '索引率', f0_method: '音高算法', protect: '辅音保护',
  main_gain: '主唱音量', backup_gain: '伴唱音量', inst_gain: '伴奏音量',
  f0_up_key: '音高偏移', rms_mix_rate: 'RMS混合率', filter_radius: '滤波半径',
  language: '目标语言', speed: '语速', tau: '转换强度',
}

function formatDate(d) { return d ? new Date(d).toLocaleString('zh-CN') : '' }
function formatDuration(s) {
  const m = Math.floor(s / 60)
  const sec = Math.floor(s % 60)
  return `${m}:${sec.toString().padStart(2, '0')}`
}

async function fetchCover() {
  loading.value = true
  try {
    cover.value = await coverApi.detail(route.params.id)
  } finally {
    loading.value = false
  }
}

async function pollStatus() {
  try {
    const status = await coverApi.status(route.params.id)
    if (cover.value) {
      cover.value.task_status = status.status
      cover.value.task_progress = status.progress
      cover.value.task_message = status.message
      if (status.audio_url) {
        cover.value.cover_audio_path = status.audio_url.replace(/^\//, '')
        cover.value.task_status = 'completed'
      }
    }
  } catch { /* ignore */ }
}

async function handleLike() {
  try {
    await coverApi.like(route.params.id)
    cover.value.like_count++
    ElMessage.success('点赞成功')
  } catch { /* handled by interceptor */ }
}

function handleDownload() {
  if (audioUrl.value) {
    const a = document.createElement('a')
    a.href = audioUrl.value
    a.download = `${cover.value?.title || 'cover'}.mp3`
    a.click()
  }
}

onMounted(() => {
  fetchCover()
  // 自动轮询状态（处理中的任务）
  pollTimer = setInterval(() => {
    if (cover.value?.task_status === 'processing' || cover.value?.task_status === 'pending') {
      pollStatus()
    }
  }, 5000)
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})
</script>

<style scoped lang="scss">
.detail-header {
  margin-bottom: 16px;
}

.player-card {
  text-align: center;
}

.cover-art {
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 20px;

  .art-placeholder {
    aspect-ratio: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    color: rgba(255, 255, 255, 0.5);
  }
}

.audio-section {
  margin: 20px 0;
}

.processing-section {
  padding: 20px;
  p { margin-top: 12px; color: var(--text-secondary); }
}

.action-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
  margin-top: 20px;
}

.info-card {
  h1 { font-size: 24px; margin-bottom: 12px; }
}

.meta-row {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;

  .meta-item {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 14px;
    color: var(--text-secondary);
  }
}

.stats-row {
  display: flex;
  gap: 40px;

  .stat-item {
    text-align: center;
    .stat-value { font-size: 24px; font-weight: 700; }
    .stat-label { font-size: 13px; color: var(--text-secondary); }
  }
}

.params-section, .tags-section {
  margin-top: 16px;
  h3 { font-size: 16px; margin-bottom: 12px; }
}
</style>
