<template>
  <el-container class="main-layout">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="header-inner">
        <div class="logo" @click="$router.push('/')">
          <el-icon :size="28"><Headset /></el-icon>
          <span class="logo-text">AI Cover Studio</span>
        </div>

        <el-menu
          :default-active="activeMenu"
          mode="horizontal"
          :ellipsis="false"
          class="nav-menu"
          router
        >
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>首页
          </el-menu-item>
          <el-menu-item index="/create">
            <el-icon><MagicStick /></el-icon>创建翻唱
          </el-menu-item>
          <el-menu-item index="/covers">
            <el-icon><VideoPlay /></el-icon>作品广场
          </el-menu-item>
          <el-menu-item index="/voices">
            <el-icon><Microphone /></el-icon>音色库
          </el-menu-item>
        </el-menu>

        <div class="header-actions">
          <template v-if="userStore.isLoggedIn">
            <el-menu mode="horizontal" router>
              <el-menu-item index="/my">
                <el-icon><Folder /></el-icon>我的作品
              </el-menu-item>
            </el-menu>
            <el-dropdown @command="handleCommand">
              <div class="user-avatar">
                <el-avatar :size="36" :src="userStore.user?.avatar">
                  {{ userStore.user?.username?.charAt(0)?.toUpperCase() }}
                </el-avatar>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">
                    <el-icon><User /></el-icon>个人中心
                  </el-dropdown-item>
                  <el-dropdown-item divided command="logout">
                    <el-icon><SwitchButton /></el-icon>退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button type="primary" @click="$router.push('/login')">登录</el-button>
            <el-button @click="$router.push('/register')">注册</el-button>
          </template>
        </div>
      </div>
    </el-header>

    <!-- 主内容区 -->
    <el-main class="main-content">
      <router-view />
    </el-main>

    <!-- 底部 -->
    <el-footer class="footer">
      <p>AI Cover Studio &copy; 2025 - 集成 AICoverGen / RVC / OpenVoice</p>
    </el-footer>
  </el-container>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import {
  Headset, HomeFilled, MagicStick, VideoPlay, Microphone,
  Folder, User, SwitchButton
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

onMounted(() => {
  userStore.fetchUser()
})

function handleCommand(command) {
  if (command === 'profile') router.push('/profile')
  else if (command === 'logout') {
    userStore.logout()
    router.push('/')
  }
}
</script>

<style scoped lang="scss">
.main-layout {
  min-height: 100vh;
}

.header {
  background: #fff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  padding: 0;
  height: 64px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-inner {
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  padding: 0 24px;
  gap: 24px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  flex-shrink: 0;

  .logo-text {
    font-size: 20px;
    font-weight: 700;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
}

.nav-menu {
  flex: 1;
  border-bottom: none;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;

  .user-avatar {
    cursor: pointer;
    display: flex;
    align-items: center;
  }
}

.main-content {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
}

.footer {
  text-align: center;
  color: var(--text-secondary);
  font-size: 14px;
  padding: 24px;
  border-top: 1px solid var(--border-color);
}
</style>
