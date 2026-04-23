<template>
  <div class="profile-page page-container">
    <h1 class="page-title">👤 个人中心</h1>

    <el-row :gutter="24">
      <el-col :span="8">
        <el-card class="profile-card">
          <div class="avatar-section">
            <el-avatar :size="80" :src="userStore.user?.avatar">
              {{ userStore.user?.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
            <el-upload :auto-upload="false" :show-file-list="false" accept="image/*"
              @change="handleAvatarChange">
              <el-button text type="primary" size="small">更换头像</el-button>
            </el-upload>
          </div>
          <el-descriptions :column="1" size="small">
            <el-descriptions-item label="用户名">{{ userStore.user?.username }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ userStore.user?.email }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">
              {{ formatDate(userStore.user?.created_at) }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card class="edit-card">
          <h3>编辑资料</h3>
          <el-form :model="editForm" label-width="80px" style="max-width: 500px">
            <el-form-item label="用户名">
              <el-input v-model="editForm.username" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="editForm.email" />
            </el-form-item>
            <el-form-item label="简介">
              <el-input v-model="editForm.bio" type="textarea" :rows="3" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="saveProfile">保存修改</el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card class="stats-card" style="margin-top: 20px">
          <h3>我的统计</h3>
          <el-row :gutter="24">
            <el-col :span="8">
              <div class="stat-item">
                <span class="stat-value">{{ stats.totalCovers }}</span>
                <span class="stat-label">翻唱作品</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="stat-item">
                <span class="stat-value">{{ stats.totalLikes }}</span>
                <span class="stat-label">获赞总数</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="stat-item">
                <span class="stat-value">{{ stats.totalPlays }}</span>
                <span class="stat-label">播放总数</span>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { userApi, coverApi } from '@/api'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const saving = ref(false)

const editForm = reactive({
  username: userStore.user?.username || '',
  email: userStore.user?.email || '',
  bio: userStore.user?.bio || '',
})

const stats = reactive({ totalCovers: 0, totalLikes: 0, totalPlays: 0 })

function formatDate(d) { return d ? new Date(d).toLocaleDateString('zh-CN') : '' }

async function handleAvatarChange(file) {
  try {
    await userApi.uploadAvatar(file.raw)
    await userStore.fetchUser()
    ElMessage.success('头像更新成功')
  } catch { /* handled */ }
}

async function saveProfile() {
  saving.value = true
  try {
    await userApi.updateProfile(editForm)
    await userStore.fetchUser()
    ElMessage.success('资料更新成功')
  } finally {
    saving.value = false
  }
}

async function fetchStats() {
  try {
    const data = await coverApi.myCovers({ page: 1, page_size: 1000 })
    const items = data.items || []
    stats.totalCovers = data.total || 0
    stats.totalLikes = items.reduce((sum, c) => sum + (c.like_count || 0), 0)
    stats.totalPlays = items.reduce((sum, c) => sum + (c.play_count || 0), 0)
  } catch { /* ignore */ }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped lang="scss">
.profile-card {
  text-align: center;

  .avatar-section {
    margin-bottom: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
  }
}

.edit-card h3, .stats-card h3 {
  font-size: 18px;
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;

  .stat-value {
    display: block;
    font-size: 28px;
    font-weight: 700;
    color: var(--primary-color);
  }

  .stat-label {
    font-size: 13px;
    color: var(--text-secondary);
  }
}
</style>
