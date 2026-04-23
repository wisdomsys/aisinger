<template>
  <div class="my-covers-page page-container">
    <h1 class="page-title">📁 我的作品</h1>

    <el-tabs v-model="activeTab" @tab-change="fetchCovers">
      <el-tab-pane label="全部" name="all" />
      <el-tab-pane label="已完成" name="completed" />
      <el-tab-pane label="处理中" name="processing" />
      <el-tab-pane label="失败" name="failed" />
    </el-tabs>

    <el-row :gutter="20" v-loading="loading">
      <el-col :xs="12" :sm="8" :md="6" v-for="cover in covers" :key="cover.id">
        <div class="my-cover-item">
          <CoverCard :cover="cover" />
          <el-popconfirm title="确定删除此作品？" @confirm="deleteCover(cover.id)">
            <template #reference>
              <el-button text type="danger" size="small" class="delete-btn">
                <el-icon><Delete /></el-icon>删除
              </el-button>
            </template>
          </el-popconfirm>
        </div>
      </el-col>
    </el-row>

    <el-empty v-if="!loading && covers.length === 0" description="暂无作品">
      <el-button type="primary" @click="$router.push('/create')">创建第一个翻唱</el-button>
    </el-empty>

    <div class="pagination" v-if="total > pageSize">
      <el-pagination v-model:current-page="page" :page-size="pageSize" :total="total"
        layout="prev, pager, next" @current-change="fetchCovers" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { coverApi } from '@/api'
import { ElMessage } from 'element-plus'
import CoverCard from '@/components/CoverCard.vue'
import { Delete } from '@element-plus/icons-vue'

const loading = ref(false)
const covers = ref([])
const page = ref(1)
const pageSize = 20
const total = ref(0)
const activeTab = ref('all')

async function fetchCovers() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (activeTab.value !== 'all') params.status = activeTab.value
    const data = await coverApi.myCovers(params)
    covers.value = data.items || []
    total.value = data.total || 0
  } finally {
    loading.value = false
  }
}

async function deleteCover(id) {
  try {
    await coverApi.delete(id)
    ElMessage.success('删除成功')
    fetchCovers()
  } catch { /* handled */ }
}

onMounted(fetchCovers)
</script>

<style scoped lang="scss">
.my-cover-item {
  position: relative;
  margin-bottom: 20px;

  .delete-btn {
    position: absolute;
    bottom: 8px;
    right: 8px;
    z-index: 10;
    background: rgba(255,255,255,0.9);
    border-radius: 4px;
  }
}

.pagination { display: flex; justify-content: center; margin-top: 32px; }
</style>
