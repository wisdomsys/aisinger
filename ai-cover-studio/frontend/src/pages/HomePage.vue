<template>
  <div class="home-page">
    <!-- Hero 区域 -->
    <section class="hero-section gradient-bg">
      <div class="hero-content">
        <h1 class="hero-title">🎵 AI Cover Studio</h1>
        <p class="hero-subtitle">
          集成 AICoverGen / RVC / OpenVoice 三大 AI 翻唱引擎<br />
          上传一首歌，选择你喜欢的音色，一键生成专属翻唱
        </p>
        <div class="hero-actions">
          <el-button type="primary" size="large" @click="$router.push('/create')">
            <el-icon><MagicStick /></el-icon>开始翻唱
          </el-button>
          <el-button size="large" plain style="color: #fff; border-color: rgba(255,255,255,0.5)" @click="$router.push('/covers')">
            <el-icon><VideoPlay /></el-icon>浏览作品
          </el-button>
        </div>
      </div>
    </section>

    <!-- 引擎介绍 -->
    <section class="engines-section page-container">
      <h2 class="section-title">三大 AI 翻唱引擎</h2>
      <el-row :gutter="24">
        <el-col :span="8" v-for="engine in engines" :key="engine.id">
          <el-card class="engine-card" shadow="hover" @click="goToCreate(engine.id)">
            <div class="engine-icon" :class="`engine-${engine.id}`">
              <el-icon :size="48">
                <Headset v-if="engine.id === 'aicovergen'" />
                <Microphone v-else-if="engine.id === 'rvc'" />
                <Connection v-else />
              </el-icon>
            </div>
            <h3>{{ engine.name }}</h3>
            <p>{{ engine.description }}</p>
            <div class="engine-features">
              <el-tag v-for="f in engine.features" :key="f" size="small" type="info">
                {{ f }}
              </el-tag>
            </div>
            <el-button type="primary" class="engine-btn" plain>
              立即使用
            </el-button>
          </el-card>
        </el-col>
      </el-row>
    </section>

    <!-- 使用流程 -->
    <section class="workflow-section page-container">
      <h2 class="section-title">简单四步，完成翻唱</h2>
      <el-row :gutter="24">
        <el-col :span="6" v-for="(step, index) in workflowSteps" :key="index">
          <div class="workflow-step">
            <div class="step-number">{{ index + 1 }}</div>
            <el-icon :size="32" class="step-icon"><component :is="step.icon" /></el-icon>
            <h4>{{ step.title }}</h4>
            <p>{{ step.desc }}</p>
          </div>
        </el-col>
      </el-row>
    </section>

    <!-- 最新作品 -->
    <section class="recent-section page-container">
      <div class="section-header">
        <h2 class="section-title">最新作品</h2>
        <el-button text type="primary" @click="$router.push('/covers')">
          查看更多 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>
      <el-row :gutter="20" v-loading="loading">
        <el-col :span="6" v-for="cover in recentCovers" :key="cover.id">
          <CoverCard :cover="cover" />
        </el-col>
        <el-empty v-if="!loading && recentCovers.length === 0" description="暂无作品" />
      </el-row>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { coverApi } from '@/api'
import CoverCard from '@/components/CoverCard.vue'
import {
  MagicStick, VideoPlay, Headset, Microphone, Connection,
  Upload, SetUp, Setting, VideoCamera, ArrowRight
} from '@element-plus/icons-vue'

const router = useRouter()
const loading = ref(false)
const recentCovers = ref([])

const engines = [
  {
    id: 'aicovergen',
    name: 'AICoverGen',
    description: '一键翻唱，使用预设 AI 音色，无需自己的音色。适合快速生成翻唱。',
    features: ['预设音色', '一键生成', '自动混音'],
  },
  {
    id: 'rvc',
    name: 'RVC',
    description: '音色克隆最强，使用自己训练的音色模型，效果最逼真。',
    features: ['音色克隆', '高保真', '自定义模型'],
  },
  {
    id: 'openvoice',
    name: 'OpenVoice',
    description: '跨语言翻唱、零样本克隆，支持中英日韩等多语言切换。',
    features: ['跨语言', '零样本', '多语言'],
  },
]

const workflowSteps = [
  { icon: 'Upload', title: '上传歌曲', desc: '上传本地歌曲文件或粘贴链接' },
  { icon: 'SetUp', title: '选择引擎', desc: '选择 AICoverGen / RVC / OpenVoice' },
  { icon: 'Setting', title: '配置参数', desc: '选择音色、调整参数' },
  { icon: 'VideoCamera', title: '生成翻唱', desc: 'AI 自动处理，等待完成' },
]

function goToCreate(engineId) {
  router.push({ path: '/create', query: { engine: engineId } })
}

onMounted(async () => {
  loading.value = true
  try {
    const data = await coverApi.list({ page: 1, page_size: 8 })
    recentCovers.value = data.items || []
  } catch {
    // 静默处理
  } finally {
    loading.value = false
  }
})
</script>

<style scoped lang="scss">
.hero-section {
  padding: 80px 24px;
  text-align: center;
  color: #fff;
}

.hero-title {
  font-size: 48px;
  font-weight: 800;
  margin-bottom: 16px;
}

.hero-subtitle {
  font-size: 18px;
  opacity: 0.9;
  margin-bottom: 32px;
  line-height: 1.8;
}

.hero-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.section-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.engines-section, .workflow-section, .recent-section {
  margin-top: 48px;
}

.engine-card {
  text-align: center;
  cursor: pointer;
  transition: transform 0.2s;

  &:hover {
    transform: translateY(-4px);
  }

  h3 {
    font-size: 20px;
    margin: 16px 0 8px;
  }

  p {
    color: var(--text-secondary);
    font-size: 14px;
    margin-bottom: 16px;
  }
}

.engine-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;

  &.engine-aicovergen {
    background: linear-gradient(135deg, #dbeafe, #bfdbfe);
    color: #3b82f6;
  }
  &.engine-rvc {
    background: linear-gradient(135deg, #dcfce7, #bbf7d0);
    color: #22c55e;
  }
  &.engine-openvoice {
    background: linear-gradient(135deg, #f3e8ff, #e9d5ff);
    color: #a855f7;
  }
}

.engine-features {
  display: flex;
  gap: 6px;
  justify-content: center;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.engine-btn {
  margin-top: 8px;
}

.workflow-step {
  text-align: center;
  padding: 24px 16px;

  .step-number {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: var(--primary-color);
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    margin: 0 auto 12px;
  }

  .step-icon {
    color: var(--primary-color);
    margin-bottom: 12px;
  }

  h4 {
    font-size: 16px;
    margin-bottom: 8px;
  }

  p {
    color: var(--text-secondary);
    font-size: 13px;
  }
}
</style>
