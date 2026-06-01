<template>
  <view class="page">
    <view class="card">
      <text class="title">ERP 进销存系统</text>
      <button
        class="login-btn"
        :disabled="loading"
        :loading="loading"
        @click="handleLogin"
      >
        {{ loading ? '登录中...' : '微信登录' }}
      </button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { wxLogin } from '../../api/auth'

const loading = ref(false)

async function handleLogin() {
  if (loading.value) return
  loading.value = true
  try {
    const res = await uni.login()
    if (!res?.code) {
      uni.showToast({ title: '获取微信授权失败', icon: 'none' })
      return
    }
    const data = await wxLogin(res.code)
    uni.setStorageSync('token', data.access_token)
    uni.switchTab({ url: '/pages/dashboard/index' })
  } catch (e: any) {
    uni.showToast({ title: e?.message || '登录失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48rpx;
}

.card {
  width: 100%;
  max-width: 560rpx;
  background: #fff;
  border-radius: 24rpx;
  padding: 64rpx 48rpx;
  box-shadow: 0 16rpx 48rpx rgba(0, 0, 0, 0.12);
}

.title {
  display: block;
  font-size: 40rpx;
  font-weight: 600;
  color: #333;
  text-align: center;
  margin-bottom: 64rpx;
}

.login-btn {
  width: 100%;
  height: 88rpx;
  line-height: 88rpx;
  background: #1890ff;
  color: #fff;
  font-size: 32rpx;
  border-radius: 12rpx;
  border: none;
}

.login-btn::after {
  border: none;
}

.login-btn[disabled] {
  background: #91d5ff;
}
</style>
