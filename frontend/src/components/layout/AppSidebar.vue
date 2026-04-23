<template>
  <div
    :class="[
      'h-full bg-dark-800 border-r border-dark-700 transition-all duration-300 flex flex-col',
      collapsed ? 'w-16' : 'w-60'
    ]"
  >
    <el-menu
      :default-active="activeMenu"
      :collapse="collapsed"
      :collapse-transition="true"
      router
      class="h-full border-r-0 bg-transparent"
    >
      <el-menu-item index="/">
        <el-icon><HomeFilled /></el-icon>
        <template #title>首页</template>
      </el-menu-item>

      <el-sub-menu index="songs">
        <template #title>
          <el-icon><MusicNote /></el-icon>
          <span>歌曲管理</span>
        </template>
        <el-menu-item index="/songs">
          <el-icon><List /></el-icon>
          <template #title>我的歌曲</template>
        </el-menu-item>
        <el-menu-item index="/songs/upload">
          <el-icon><Upload /></el-icon>
          <template #title>上传歌曲</template>
        </el-menu-item>
      </el-sub-menu>

      <el-sub-menu index="covers">
        <template #title>
          <el-icon><Microphone /></el-icon>
          <span>AI翻唱</span>
        </template>
        <el-menu-item index="/covers/create">
          <el-icon><MagicStick /></el-icon>
          <template #title>创建翻唱</template>
        </el-menu-item>
        <el-menu-item index="/covers">
          <el-icon><Files /></el-icon>
          <template #title>我的翻唱</template>
        </el-menu-item>
      </el-sub-menu>

      <div class="flex-1"></div>

      <el-menu-item index="/profile">
        <el-icon><UserFilled /></el-icon>
        <template #title>个人中心</template>
      </el-menu-item>
    </el-menu>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  HomeFilled,
  MusicNote,
  List,
  Upload,
  Microphone,
  MagicStick,
  Files,
  UserFilled
} from '@element-plus/icons-vue'

defineProps({
  collapsed: {
    type: Boolean,
    default: false
  }
})

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>
