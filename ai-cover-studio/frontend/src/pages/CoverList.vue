<template>
  <div class="cover-list-page page-container">
    <h1 class="page-title">🎵 作品广场</h1>

    <!-- 筛选栏 -->
    <div class="filter-bar card">
      <el-row :gutter="16" align="middle">
        <el-col :span="6">
          <el-select v-model="filters.engine_type" placeholder="全部引擎" clearable @change="fetchCovers">
            <el-option label="AICoverGen" value="aicovergen" />
            <el-option label="RVC" value="rvc" />
            <el-option label="OpenVoice" value="openvoice" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="filters.status" placeholder="全部状态" clearable @change="fetchCovers">
            <el-option label="已完成" value="completed" />
            <el-option label="处理中" value="processing" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-col>
        <el-col :span="12" style="text-align: right">
          <el-button type="primary" @click="$router.push('/create')">
            <el-icon><Plus /></el-icon>创建翻唱
          </el-button>
        </el-col>
      </el-row>
    </div>

    <!-- 作品列表 -->
    <el-row :gutter="20" v-loading="loading">
      <el-col :xs="12" :sm="8" :md="6" v-for="cover in covers" :key="cover.id">
        <CoverCard :cover="cover" />
      </el-col>
    </el-row>

    <el-empty v-if="!loading && covers.length === 0" description="暂无作品" />

    <!-- 分页 -->
    <div class="pagination" v-if="total > pageSize">
      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @current-change="fetchCovers"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { coverApi } from '@/api'
import CoverCard from '@/components/CoverCard.vue'
import { Plus } from '@element-plus/icons-vue'

const loading = ref(false)
const covers = ref([])
const page = ref(1)
const pageSize = 20
const total = ref(0)

const filters = ref({
  engine_type: '',
  status: '',
})

async function fetchCovers() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (filters.value.engine_type) params.engine_type = filters.value.engine_type
    if (filters.value.status) params.status = filters.value.status
    const data = await coverApi.list(params)
    covers.value = data.items || []
    total.value = data.total || 0
  } finally {
    loading.value = false
  }
}

onMounted(fetchCovers)
</script>

<style scoped lang="scss">
.filter-bar {
  margin-bottom: 24px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}
</style>
