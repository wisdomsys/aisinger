<template>
  <div class="cover-card" @click="$router.push(`/covers/${cover.id}`)">
    <div class="cover-image">
      <el-image :src="coverImage" fit="cover">
        <template #error>
          <div class="image-placeholder">
            <el-icon :size="32"><VideoPlay /></el-icon>
          </div>
        </template>
      </el-image>
      <div class="cover-status" v-if="cover.task_status !== 'completed'">
        <el-tag :type="statusType" size="small">{{ statusText }}</el-tag>
      </div>
    </div>
    <div class="cover-info">
      <h4 class="cover-title">{{ cover.title }}</h4>
      <div class="cover-meta">
        <el-tag :class="`engine-tag-${cover.engine_type}`" size="small">
          {{ engineName }}
        </el-tag>
        <span class="cover-date">{{ formatDate(cover.created_at) }}</span>
      </div>
      <div class="cover-stats">
        <span><el-icon><Headset /></el-icon> {{ cover.play_count }}</span>
        <span><el-icon><Star /></el-icon> {{ cover.like_count }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { VideoPlay, Headset, Star } from '@element-plus/icons-vue'

const props = defineProps({
  cover: { type: Object, required: true },
})

const engineMap = {
  aicovergen: 'AICoverGen',
  rvc: 'RVC',
  openvoice: 'OpenVoice',
}

const engineName = computed(() => engineMap[props.cover.engine_type] || props.cover.engine_type)

const statusMap = {
  pending: { text: '等待中', type: 'info' },
  processing: { text: '处理中', type: 'warning' },
  completed: { text: '已完成', type: 'success' },
  failed: { text: '失败', type: 'danger' },
}

const statusText = computed(() => statusMap[props.cover.task_status]?.text || props.cover.task_status)
const statusType = computed(() => statusMap[props.cover.task_status]?.type || 'info')

const coverImage = computed(() => props.cover.cover_image || '')

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>

<style scoped lang="scss">
.cover-card {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  }
}

.cover-image {
  position: relative;
  aspect-ratio: 1;
  background: linear-gradient(135deg, #667eea, #764ba2);

  .image-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: rgba(255, 255, 255, 0.6);
  }

  .cover-status {
    position: absolute;
    top: 8px;
    right: 8px;
  }
}

.cover-info {
  padding: 12px;
}

.cover-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cover-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.cover-date {
  font-size: 12px;
  color: var(--text-secondary);
}

.cover-stats {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: var(--text-secondary);

  span {
    display: flex;
    align-items: center;
    gap: 4px;
  }
}
</style>
