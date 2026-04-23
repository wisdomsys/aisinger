<template>
  <div class="voice-list-page page-container">
    <h1 class="page-title">🎤 音色库</h1>

    <div class="filter-bar card">
      <el-row :gutter="16" align="middle">
        <el-col :span="6">
          <el-select v-model="filters.engine_type" placeholder="全部引擎" clearable @change="fetchVoices">
            <el-option label="AICoverGen" value="aicovergen" />
            <el-option label="RVC" value="rvc" />
            <el-option label="OpenVoice" value="openvoice" />
          </el-select>
        </el-col>
        <el-col :span="18" style="text-align: right">
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>上传音色
          </el-button>
        </el-col>
      </el-row>
    </div>

    <el-row :gutter="20" v-loading="loading">
      <el-col :span="8" v-for="voice in voices" :key="voice.id">
        <el-card class="voice-card" shadow="hover">
          <div class="voice-header">
            <el-avatar :size="48" :icon="Microphone" />
            <div>
              <h3>{{ voice.name }}</h3>
              <el-tag :class="`engine-tag-${voice.engine_type}`" size="small">
                {{ engineMap[voice.engine_type] }}
              </el-tag>
            </div>
          </div>
          <p class="voice-desc">{{ voice.description || '暂无描述' }}</p>
          <div class="voice-meta">
            <span>{{ formatDate(voice.created_at) }}</span>
            <el-tag v-if="voice.is_public" size="small" type="success">公开</el-tag>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-empty v-if="!loading && voices.length === 0" description="暂无音色" />

    <div class="pagination" v-if="total > pageSize">
      <el-pagination v-model:current-page="page" :page-size="pageSize" :total="total"
        layout="prev, pager, next" @current-change="fetchVoices" />
    </div>

    <!-- 创建音色对话框 -->
    <el-dialog v-model="showCreateDialog" title="上传音色" width="500px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="音色名称">
          <el-input v-model="createForm.name" placeholder="给音色起个名字" />
        </el-form-item>
        <el-form-item label="引擎类型">
          <el-select v-model="createForm.engine_type" placeholder="选择引擎">
            <el-option label="RVC（音色克隆）" value="rvc" />
            <el-option label="OpenVoice（零样本克隆）" value="openvoice" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="createForm.description" type="textarea" :rows="2" />
        </el-form-item>

        <!-- RVC 文件上传 -->
        <template v-if="createForm.engine_type === 'rvc'">
          <el-form-item label="RVC 模型">
            <el-upload :auto-upload="false" :limit="1" accept=".pth" @change="(f) => rvcModelFile = f.raw">
              <el-button size="small">选择 .pth 模型文件</el-button>
            </el-upload>
          </el-form-item>
          <el-form-item label="RVC 索引">
            <el-upload :auto-upload="false" :limit="1" accept=".index" @change="(f) => rvcIndexFile = f.raw">
              <el-button size="small">选择 .index 索引文件</el-button>
            </el-upload>
          </el-form-item>
        </template>

        <!-- OpenVoice 文件上传 -->
        <template v-if="createForm.engine_type === 'openvoice'">
          <el-form-item label="参考音频">
            <el-upload :auto-upload="false" :limit="1" accept=".mp3,.wav,.flac" @change="(f) => refAudioFile = f.raw">
              <el-button size="small">选择参考音频文件</el-button>
            </el-upload>
          </el-form-item>
        </template>

        <el-form-item label="是否公开">
          <el-switch v-model="createForm.is_public" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="createVoice">上传</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { voiceApi } from '@/api'
import { ElMessage } from 'element-plus'
import { Plus, Microphone } from '@element-plus/icons-vue'

const loading = ref(false)
const voices = ref([])
const page = ref(1)
const pageSize = 12
const total = ref(0)
const showCreateDialog = ref(false)
const creating = ref(false)

const filters = ref({ engine_type: '' })

const createForm = ref({ name: '', engine_type: 'rvc', description: '', is_public: false })
const rvcModelFile = ref(null)
const rvcIndexFile = ref(null)
const refAudioFile = ref(null)

const engineMap = { aicovergen: 'AICoverGen', rvc: 'RVC', openvoice: 'OpenVoice' }

async function fetchVoices() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (filters.value.engine_type) params.engine_type = filters.value.engine_type
    const data = await voiceApi.list(params)
    voices.value = data.items || []
    total.value = data.total || 0
  } finally {
    loading.value = false
  }
}

async function createVoice() {
  if (!createForm.value.name) { ElMessage.warning('请输入音色名称'); return }
  creating.value = true
  try {
    const formData = new FormData()
    formData.append('name', createForm.value.name)
    formData.append('description', createForm.value.description)
    formData.append('engine_type', createForm.value.engine_type)
    formData.append('is_public', String(createForm.value.is_public))
    if (rvcModelFile.value) formData.append('rvc_model', rvcModelFile.value)
    if (rvcIndexFile.value) formData.append('rvc_index', rvcIndexFile.value)
    if (refAudioFile.value) formData.append('voice_file', refAudioFile.value)
    await voiceApi.create(formData)
    ElMessage.success('音色上传成功')
    showCreateDialog.value = false
    createForm.value = { name: '', engine_type: 'rvc', description: '', is_public: false }
    rvcModelFile.value = null
    rvcIndexFile.value = null
    refAudioFile.value = null
    fetchVoices()
  } finally {
    creating.value = false
  }
}

function formatDate(d) { return d ? new Date(d).toLocaleDateString('zh-CN') : '' }

onMounted(fetchVoices)
</script>

<style scoped lang="scss">
.filter-bar { margin-bottom: 24px; }

.voice-card {
  margin-bottom: 20px;

  .voice-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;

    h3 { font-size: 16px; margin-bottom: 4px; }
  }

  .voice-desc {
    font-size: 14px;
    color: var(--text-secondary);
    margin-bottom: 12px;
  }

  .voice-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 13px;
    color: var(--text-secondary);
  }
}

.pagination { display: flex; justify-content: center; margin-top: 32px; }
</style>
