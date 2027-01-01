<script setup>
import {
  ref,
  onMounted,
  onUnmounted
} from 'vue'

import {
  startWebSocket,
  stopWebSocket,
  wsConnected
} from '@/services/websocket'

import { RouterView } from 'vue-router'

import AppSidebar from '@/components/AppSidebar.vue'
import AppHeader from '@/components/AppHeader.vue'

import { useSystemStore } from '@/stores/system'

const system = useSystemStore()

const sidebarOpen = ref(false)

let healthTimer = null

onMounted(() => {

  system.checkHealth()

  startWebSocket()

  healthTimer = setInterval(() => {
    system.checkHealth()
  }, 10000)

})

onUnmounted(() => {
  stopWebSocket()

  clearInterval(healthTimer)
})
</script>

<template>
  <div
    class="min-h-screen flex
           bg-sg-background text-sg-text"
  >

    <!-- Desktop sidebar -->
    <div
      class="hidden lg:block fixed
             inset-y-0 left-0 z-30"
    >
      <AppSidebar />
    </div>

    <!-- Mobile overlay -->
    <div
      v-if="sidebarOpen"
      class="lg:hidden fixed inset-0
             bg-black/60 z-40"
      @click="sidebarOpen = false"
    ></div>

    <!-- Mobile sidebar -->
    <Transition name="sidebar">

      <div
        v-if="sidebarOpen"
        class="lg:hidden fixed inset-y-0
               left-0 z-50"
      >

        <AppSidebar
          @close="sidebarOpen = false"
        />

      </div>

    </Transition>

    <!-- Main content -->
    <div
      class="flex-1 min-w-0 flex flex-col
             lg:ml-64"
    >

      <AppHeader
        @toggle-sidebar="
          sidebarOpen = !sidebarOpen
        "
      />

        <div
            class="flex items-center justify-end gap-2
                    px-6 py-2 text-xs
                    bg-sg-sidebar border-b border-sg-border"
            :class="wsConnected
                ? 'text-sg-success'
                : 'text-sg-warning'"
            >

            <span
                class="w-2 h-2 rounded-full"
                :class="wsConnected
                ? 'bg-sg-success animate-pulse'
                : 'bg-sg-warning'"
            ></span>

            {{
                wsConnected
                ? 'WebSocket povezan'
                : 'REST polling – rezervni način rada'
            }}

        </div>

      <main class="flex-1 p-4 sm:p-6">

        <RouterView />

      </main>

      <footer
        class="px-6 py-4 border-t
               border-sg-border text-xs
               text-sg-muted"
      >

        SenseGuard IoT · Industrial Monitoring
        & Anomaly Detection

      </footer>

    </div>

  </div>
</template>

<style scoped>
.sidebar-enter-active,
.sidebar-leave-active {
  transition: transform 0.2s ease;
}

.sidebar-enter-from,
.sidebar-leave-to {
  transform: translateX(-100%);
}
</style>