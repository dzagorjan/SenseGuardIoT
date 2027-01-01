import { ref } from 'vue'

export const wsConnected = ref(false)

let socket = null
let reconnectTimer = null
let refreshTimer = null
let stopped = true

const listeners = new Set()

function scheduleRefresh() {
  if (refreshTimer !== null) return

  refreshTimer = setTimeout(() => {
    refreshTimer = null

    for (const listener of listeners) {
      listener()
    }
  }, 300)
}

export function subscribeToUpdates(callback) {
  listeners.add(callback)

  return () => {
    listeners.delete(callback)
  }
}

function connect() {
  if (stopped || socket) return

  const protocol =
    window.location.protocol === 'https:'
      ? 'wss:'
      : 'ws:'

  socket = new WebSocket(
    `${protocol}//${window.location.host}/ws`
  )

  socket.onopen = () => {
    wsConnected.value = true
    scheduleRefresh()
  }

  socket.onmessage = event => {
    try {
      const message = JSON.parse(event.data)

      if (message.type === 'telemetry_update') {
        scheduleRefresh()
      }
    } catch (error) {
      console.error('WebSocket message error:', error)
    }
  }

  socket.onerror = () => {
    socket?.close()
  }

  socket.onclose = () => {
    wsConnected.value = false
    socket = null

    if (!stopped) {
      reconnectTimer = setTimeout(connect, 3000)
    }
  }
}

export function startWebSocket() {
  if (!stopped) return

  stopped = false
  connect()
}

export function stopWebSocket() {
  stopped = true

  clearTimeout(reconnectTimer)
  clearTimeout(refreshTimer)

  refreshTimer = null
  wsConnected.value = false

  if (socket) {
    socket.onclose = null
    socket.onerror = null
    socket.onopen = null
    socket.onmessage = null
    socket.close()
    socket = null
  }
}
