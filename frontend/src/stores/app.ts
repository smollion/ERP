import { defineStore } from 'pinia'
import { ref, onMounted, onUnmounted } from 'vue'

export const useAppStore = defineStore('app', () => {
  const collapsed = ref(false)
  const isMobile = ref(window.innerWidth < 768)

  function toggleCollapsed() {
    collapsed.value = !collapsed.value
  }

  function onResize() {
    isMobile.value = window.innerWidth < 768
    if (isMobile.value) {
      collapsed.value = true
    }
  }

  return { collapsed, isMobile, toggleCollapsed, onResize }
})
