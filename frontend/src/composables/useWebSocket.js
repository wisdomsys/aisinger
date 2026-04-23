import { ref, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useCoverStore } from '@/stores/cover'
import { TASK_STATUS } from '@/utils/constants'

export function useWebSocket() {
  const ws = ref(null)
  const isConnected = ref(false)
  const reconnectTimer = ref(null)
  const reconnectAttempts = ref(0)
  const maxReconnectAttempts = 5
  const reconnectDelay = 3000
  const messageHandlers = ref(new Map())

  function connect(taskId = null) {
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      return
    }

    const authStore = useAuthStore()
    const wsBase = import.meta.env.VITE_WS_BASE_URL
    let url = `${wsBase}/progress`
    if (taskId) {
      url += `?task_id=${taskId}`
    }
    if (authStore.token) {
      url += `${taskId ? '&' : '?'}token=${authStore.token}`
    }

    try {
      ws.value = new WebSocket(url)

      ws.value.onopen = () => {
        isConnected.value = true
        reconnectAttempts.value = 0
      }

      ws.value.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          handleMessage(data)
        } catch (e) {
          console.error('WebSocket message parse error:', e)
        }
      }

      ws.value.onclose = (event) => {
        isConnected.value = false
        if (!event.wasClean && reconnectAttempts.value < maxReconnectAttempts) {
          reconnectAttempts.value += 1
          reconnectTimer.value = setTimeout(() => {
            connect(taskId)
          }, reconnectDelay * reconnectAttempts.value)
        }
      }

      ws.value.onerror = (error) => {
        console.error('WebSocket error:', error)
        isConnected.value = false
      }
    } catch (error) {
      console.error('WebSocket connect error:', error)
    }
  }

  function handleMessage(data) {
    const coverStore = useCoverStore()

    if (data.type === 'progress' && data.task_id) {
      coverStore.updateCoverProgress(data.task_id, {
        progress: data.progress ?? 0,
        status: data.status ?? TASK_STATUS.PROCESSING,
        message: data.message ?? ''
      })
    }

    if (data.type === 'completed' && data.task_id) {
      coverStore.updateCoverProgress(data.task_id, {
        progress: 100,
        status: TASK_STATUS.COMPLETED,
        message: '生成完成'
      })
    }

    if (data.type === 'failed' && data.task_id) {
      coverStore.updateCoverProgress(data.task_id, {
        progress: 0,
        status: TASK_STATUS.FAILED,
        message: data.error || '生成失败'
      })
    }

    const handler = messageHandlers.value.get(data.type)
    if (handler) {
      handler(data)
    }
  }

  function on(eventType, handler) {
    messageHandlers.value.set(eventType, handler)
  }

  function off(eventType) {
    messageHandlers.value.delete(eventType)
  }

  function send(data) {
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      ws.value.send(JSON.stringify(data))
    }
  }

  function disconnect() {
    if (reconnectTimer.value) {
      clearTimeout(reconnectTimer.value)
      reconnectTimer.value = null
    }
    if (ws.value) {
      ws.value.close()
      ws.value = null
    }
    isConnected.value = false
    reconnectAttempts.value = 0
    messageHandlers.value.clear()
  }

  onUnmounted(() => {
    disconnect()
  })

  return {
    ws,
    isConnected,
    connect,
    disconnect,
    send,
    on,
    off
  }
}
