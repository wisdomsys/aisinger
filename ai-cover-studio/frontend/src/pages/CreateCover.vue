<template>
  <div class="create-cover-page page-container">
    <h1 class="page-title gradient-text">🎵 创建翻唱</h1>

    <el-steps :active="currentStep" finish-status="success" align-center class="steps-bar">
      <el-step title="上传歌曲" />
      <el-step title="选择引擎" />
      <el-step title="配置参数" />
      <el-step title="提交任务" />
    </el-steps>

    <!-- 步骤 1: 上传歌曲 -->
    <div v-show="currentStep === 0" class="step-content card">
      <h3>上传歌曲文件</h3>
      <p class="step-desc">支持 MP3、WAV、FLAC、OGG 格式，最大 100MB</p>
      <el-upload
        ref="songUploadRef"
        drag
        :auto-upload="false"
        :limit="1"
        accept=".mp3,.wav,.flac,.ogg,.m4a"
        :on-change="handleSongChange"
        :on-exceed="() => ElMessage.warning('只能上传一个文件')"
      >
        <el-icon :size="48"><Upload /></el-icon>
        <div>拖拽文件到此处，或 <em>点击上传</em></div>
      </el-upload>
      <div v-if="songFile" class="file-info">
        <el-icon><Document /></el-icon>
        <span>{{ songFile.name }}</span>
        <el-button text type="danger" @click="removeSong">移除</el-button>
      </div>
      <el-input
        v-model="coverTitle"
        placeholder="请输入作品标题"
        size="large"
        style="margin-top: 20px"
      />
    </div>

    <!-- 步骤 2: 选择引擎 -->
    <div v-show="currentStep === 1" class="step-content">
      <h3 style="margin-bottom: 20px">选择翻唱引擎</h3>
      <el-row :gutter="20">
        <el-col :span="8" v-for="engine in engines" :key="engine.id">
          <el-card
            class="engine-select-card"
            :class="{ active: selectedEngine === engine.id }"
            shadow="hover"
            @click="selectEngine(engine.id)"
          >
            <div class="engine-check" v-if="selectedEngine === engine.id">
              <el-icon color="#22c55e" :size="24"><CircleCheckFilled /></el-icon>
            </div>
            <h3>{{ engine.name }}</h3>
            <p>{{ engine.description }}</p>
            <div class="engine-use-case">
              <strong>适用场景：</strong>{{ engine.useCase }}
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 步骤 3: 配置参数 -->
    <div v-show="currentStep === 2" class="step-content card">
      <!-- AICoverGen 参数 -->
      <template v-if="selectedEngine === 'aicovergen'">
        <h3>AICoverGen 参数配置</h3>
        <el-form label-width="140px" :model="aicgParams">
          <el-form-item label="预设音色模型">
            <el-select v-model="aicgParams.voice_model" placeholder="选择预设音色" filterable>
              <el-option v-for="m in availableModels" :key="m.id" :label="m.name" :value="m.id" />
            </el-select>
          </el-form-item>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="音高变化">
                <el-slider v-model="aicgParams.pitch_change" :min="-3" :max="3" :step="1" show-input />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="整体变调(半音)">
                <el-slider v-model="aicgParams.pitch_change_all" :min="-12" :max="12" :step="1" show-input />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="音色索引率">
                <el-slider v-model="aicgParams.index_rate" :min="0" :max="1" :step="0.05" show-input />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="辅音保护率">
                <el-slider v-model="aicgParams.protect" :min="0" :max="0.5" :step="0.01" show-input />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="主唱音量(dB)">
                <el-slider v-model="aicgParams.main_gain" :min="-20" :max="20" show-input />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="伴唱音量(dB)">
                <el-slider v-model="aicgParams.backup_gain" :min="-20" :max="20" show-input />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="伴奏音量(dB)">
                <el-slider v-model="aicgParams.inst_gain" :min="-20" :max="20" show-input />
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="输出格式">
            <el-radio-group v-model="aicgParams.output_format">
              <el-radio-button value="mp3">MP3</el-radio-button>
              <el-radio-button value="wav">WAV</el-radio-button>
            </el-radio-group>
          </el-form-item>
        </el-form>
      </template>

      <!-- RVC 参数 -->
      <template v-if="selectedEngine === 'rvc'">
        <h3>RVC 参数配置</h3>
        <el-alert type="info" :closable="false" style="margin-bottom: 20px">
          RVC 需要选择你已上传的音色模型。请先在音色库中上传 RVC 模型文件。
        </el-alert>
        <el-form label-width="140px" :model="rvcParams">
          <el-form-item label="选择音色">
            <el-select v-model="selectedVoiceId" placeholder="选择已上传的 RVC 音色" filterable>
              <el-option v-for="v in rvcVoices" :key="v.id" :label="v.name" :value="v.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="音高偏移(半音)">
            <el-slider v-model="rvcParams.f0_up_key" :min="-12" :max="12" show-input />
          </el-form-item>
          <el-form-item label="音高检测算法">
            <el-radio-group v-model="rvcParams.f0_method">
              <el-radio-button value="rmvpe">RMVPE (推荐)</el-radio-button>
              <el-radio-button value="crepe">CREPE</el-radio-button>
              <el-radio-button value="harvest">Harvest</el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="索引混合率">
                <el-slider v-model="rvcParams.index_rate" :min="0" :max="1" :step="0.05" show-input />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="辅音保护率">
                <el-slider v-model="rvcParams.protect" :min="0" :max="0.5" :step="0.01" show-input />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </template>

      <!-- OpenVoice 参数 -->
      <template v-if="selectedEngine === 'openvoice'">
        <h3>OpenVoice 参数配置</h3>
        <el-alert type="info" :closable="false" style="margin-bottom: 20px">
          OpenVoice 需要选择参考音色。请先在音色库中上传参考音频。
        </el-alert>
        <el-form label-width="140px" :model="ovParams">
          <el-form-item label="选择参考音色">
            <el-select v-model="selectedVoiceId" placeholder="选择已上传的参考音色" filterable>
              <el-option v-for="v in ovVoices" :key="v.id" :label="v.name" :value="v.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="目标语言">
            <el-radio-group v-model="ovParams.language">
              <el-radio-button value="ZH">中文</el-radio-button>
              <el-radio-button value="EN">英语</el-radio-button>
              <el-radio-button value="JP">日语</el-radio-button>
              <el-radio-button value="KR">韩语</el-radio-button>
              <el-radio-button value="ES">西班牙语</el-radio-button>
              <el-radio-button value="FR">法语</el-radio-button>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="语速">
            <el-slider v-model="ovParams.speed" :min="0.5" :max="2.0" :step="0.1" show-input />
          </el-form-item>
          <el-form-item label="转换强度">
            <el-slider v-model="ovParams.tau" :min="0" :max="1" :step="0.05" show-input />
          </el-form-item>
        </el-form>
      </template>
    </div>

    <!-- 步骤 4: 确认提交 -->
    <div v-show="currentStep === 3" class="step-content card">
      <h3>确认翻唱任务</h3>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="作品标题">{{ coverTitle }}</el-descriptions-item>
        <el-descriptions-item label="歌曲文件">{{ songFile?.name }}</el-descriptions-item>
        <el-descriptions-item label="翻唱引擎">
          <el-tag :class="`engine-tag-${selectedEngine}`">
            {{ engines.find(e => e.id === selectedEngine)?.name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="音色">
          {{ selectedVoiceId ? getVoiceName(selectedVoiceId) : '预设音色' }}
        </el-descriptions-item>
      </el-descriptions>
    </div>

    <!-- 导航按钮 -->
    <div class="step-actions">
      <el-button v-if="currentStep > 0" @click="currentStep--">上一步</el-button>
      <el-button v-if="currentStep < 3" type="primary" @click="nextStep" :disabled="!canNext">
        下一步
      </el-button>
      <el-button
        v-if="currentStep === 3"
        type="primary"
        size="large"
        :loading="submitting"
        @click="submitTask"
      >
        <el-icon><VideoCamera /></el-icon>开始生成翻唱
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { coverApi, voiceApi, engineApi } from '@/api'
import {
  Upload, Document, CircleCheckFilled, VideoCamera
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const currentStep = ref(0)
const songFile = ref(null)
const songUploadRef = ref(null)
const coverTitle = ref('')
const selectedEngine = ref('')
const selectedVoiceId = ref('')
const submitting = ref(false)
const availableModels = ref([])
const rvcVoices = ref([])
const ovVoices = ref([])

// 引擎参数
const aicgParams = ref({
  voice_model: '', pitch_change: 0, pitch_change_all: 0,
  index_rate: 0.5, filter_radius: 3, rms_mix_rate: 0.25,
  f0_method: 'rmvpe', protect: 0.33,
  main_gain: 0, backup_gain: 0, inst_gain: 0,
  reverb_rm_size: 0.15, reverb_wet: 0.2, reverb_dry: 0.8, reverb_damping: 0.7,
  output_format: 'mp3',
})

const rvcParams = ref({
  f0_up_key: 0, f0_method: 'rmvpe', index_rate: 0.5,
  filter_radius: 3, rms_mix_rate: 0.25, protect: 0.33, output_format: 'mp3',
})

const ovParams = ref({
  language: 'ZH', speed: 1.0, tau: 0.3, enable_watermark: true, output_format: 'mp3',
})

const engines = [
  { id: 'aicovergen', name: 'AICoverGen', description: '一键翻唱，使用预设AI音色', useCase: '不想用自己的音色，直接选预设模型翻唱' },
  { id: 'rvc', name: 'RVC', description: '音色克隆最强', useCase: '想用自己的音色翻唱，效果最逼真' },
  { id: 'openvoice', name: 'OpenVoice', description: '跨语言翻唱、零样本克隆', useCase: '想把中文歌唱成英文版，或跨语言翻唱' },
]

const canNext = computed(() => {
  if (currentStep.value === 0) return songFile.value && coverTitle.value
  if (currentStep.value === 1) return !!selectedEngine.value
  if (currentStep.value === 2) {
    if (selectedEngine.value === 'aicovergen') return !!aicgParams.value.voice_model
    if (selectedEngine.value === 'rvc') return !!selectedVoiceId.value
    if (selectedEngine.value === 'openvoice') return !!selectedVoiceId.value
  }
  return true
})

function handleSongChange(file) {
  songFile.value = file.raw
  if (!coverTitle.value) {
    coverTitle.value = file.name.replace(/\.[^.]+$/, '')
  }
}

function removeSong() {
  songFile.value = null
  songUploadRef.value?.clearFiles()
}

function selectEngine(id) {
  selectedEngine.value = id
  selectedVoiceId.value = ''
}

function getVoiceName(id) {
  const v = [...rvcVoices.value, ...ovVoices.value].find(v => v.id === id)
  return v?.name || '未知'
}

async function nextStep() {
  if (currentStep.value === 1 && selectedEngine.value) {
    // 加载引擎相关数据
    if (selectedEngine.value === 'aicovergen') {
      try {
        const data = await engineApi.models('aicovergen')
        availableModels.value = data.models || []
      } catch { availableModels.value = [] }
    } else if (selectedEngine.value === 'rvc') {
      try {
        const data = await voiceApi.list({ engine_type: 'rvc', page_size: 100 })
        rvcVoices.value = data.items || []
      } catch { rvcVoices.value = [] }
    } else if (selectedEngine.value === 'openvoice') {
      try {
        const data = await voiceApi.list({ engine_type: 'openvoice', page_size: 100 })
        ovVoices.value = data.items || []
      } catch { ovVoices.value = [] }
    }
  }
  currentStep.value++
}

async function submitTask() {
  submitting.value = true
  try {
    const formData = new FormData()
    formData.append('title', coverTitle.value)
    formData.append('engine_type', selectedEngine.value)
    formData.append('song_file', songFile.value)
    formData.append('voice_profile_id', selectedVoiceId.value || '')
    formData.append('is_public', 'true')
    formData.append('tags', '')

    // 添加引擎特定参数
    if (selectedEngine.value === 'aicovergen') {
      Object.entries(aicgParams.value).forEach(([k, v]) => formData.append(k, v))
    } else if (selectedEngine.value === 'rvc') {
      Object.entries(rvcParams.value).forEach(([k, v]) => formData.append(k, v))
    } else if (selectedEngine.value === 'openvoice') {
      Object.entries(ovParams.value).forEach(([k, v]) => formData.append(k, v))
    }

    const result = await coverApi.create(formData)
    ElMessage.success('翻唱任务已提交！')
    router.push(`/covers/${result.id}`)
  } catch (e) {
    console.error(e)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  if (route.query.engine) {
    selectedEngine.value = route.query.engine
    currentStep.value = 1
  }
})
</script>

<style scoped lang="scss">
.steps-bar {
  margin-bottom: 32px;
}

.step-content {
  margin-bottom: 24px;
}

.step-desc {
  color: var(--text-secondary);
  margin-bottom: 16px;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
  padding: 8px 12px;
  background: #f0f9ff;
  border-radius: 6px;
}

.engine-select-card {
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
  border: 2px solid transparent;

  &.active {
    border-color: var(--primary-color);
  }

  &:hover {
    transform: translateY(-2px);
  }

  .engine-check {
    position: absolute;
    top: 12px;
    right: 12px;
  }

  h3 {
    font-size: 18px;
    margin-bottom: 8px;
  }

  p {
    color: var(--text-secondary);
    font-size: 14px;
    margin-bottom: 12px;
  }

  .engine-use-case {
    font-size: 13px;
    color: var(--text-secondary);
    background: #f8fafc;
    padding: 8px 12px;
    border-radius: 6px;
  }
}

.step-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 24px;
}
</style>
