export const ENGINE_TYPES = {
  AI_COVER_GEN: 'aicovergen',
  RVC: 'rvc',
  OPENVOICE: 'openvoice'
}

export const ENGINE_LABELS = {
  [ENGINE_TYPES.AI_COVER_GEN]: 'AI智能翻唱',
  [ENGINE_TYPES.RVC]: '音色克隆翻唱',
  [ENGINE_TYPES.OPENVOICE]: '跨语言翻唱'
}

export const ENGINE_DESCRIPTIONS = {
  [ENGINE_TYPES.AI_COVER_GEN]: '无需自己的音色，使用AI预设音色一键翻唱',
  [ENGINE_TYPES.RVC]: '使用自己训练的音色模型，最真实的音色还原',
  [ENGINE_TYPES.OPENVOICE]: '零样本音色克隆，支持跨语言翻唱'
}

export const TASK_STATUS = {
  PENDING: 'pending',
  PROCESSING: 'processing',
  COMPLETED: 'completed',
  FAILED: 'failed',
  CANCELLED: 'cancelled'
}

export const TASK_STATUS_LABELS = {
  [TASK_STATUS.PENDING]: '等待中',
  [TASK_STATUS.PROCESSING]: '处理中',
  [TASK_STATUS.COMPLETED]: '已完成',
  [TASK_STATUS.FAILED]: '失败',
  [TASK_STATUS.CANCELLED]: '已取消'
}

export const TASK_STATUS_TYPES = {
  [TASK_STATUS.PENDING]: 'info',
  [TASK_STATUS.PROCESSING]: 'warning',
  [TASK_STATUS.COMPLETED]: 'success',
  [TASK_STATUS.FAILED]: 'danger',
  [TASK_STATUS.CANCELLED]: 'info'
}

export const F0_METHODS = [
  { label: 'PM (Pitch Marking)', value: 'pm' },
  { label: ' Harvest', value: 'harvest' },
  { label: 'Crepe', value: 'crepe' },
  { label: 'Crepe-tiny', value: 'crepe-tiny' },
  { label: 'Dio', value: 'dio' },
  { label: 'RMVPE', value: 'rmvpe' }
]

export const TARGET_LANGUAGES = [
  { label: '英语 (EN)', value: 'EN' },
  { label: '中文 (ZH)', value: 'ZH' },
  { label: '日语 (JP)', value: 'JP' },
  { label: '韩语 (KR)', value: 'KR' },
  { label: '西班牙语 (ES)', value: 'ES' },
  { label: '法语 (FR)', value: 'FR' }
]

export const ALLOWED_AUDIO_TYPES = [
  'audio/mpeg',
  'audio/wav',
  'audio/flac',
  'audio/ogg',
  'audio/aac',
  'audio/mp4'
]

export const MAX_FILE_SIZE = 100 * 1024 * 1024

export const COVER_STEPS = [
  { title: '选择源歌曲', description: '上传或选择一首歌曲' },
  { title: '选择AI引擎', description: '选择翻唱引擎' },
  { title: '配置参数', description: '调整生成参数' },
  { title: '生成翻唱', description: '提交并等待生成' }
]
