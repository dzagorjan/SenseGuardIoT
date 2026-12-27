<script setup>
import {
  ref,
  computed,
  onMounted,
  onUnmounted
} from 'vue'

import { useRoute } from 'vue-router'

import {
  Menu,
  Clock,
  RefreshCw
} from 'lucide-vue-next'

import { useSystemStore } from '@/stores/system'

defineEmits(['toggle-sidebar'])

const route = useRoute()
const system = useSystemStore()

const now = ref(new Date())

let timer = null

const pageTitle = computed(
  () => route.meta.title || 'Dashboard'
)

const formattedTime = computed(() =>
  now.value.toLocaleTimeString('hr-HR', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
)

const formattedDate = computed(() =>
  now.value.toLocaleDateString('hr-HR')
)

onMounted(() => {

  timer = setInterval(() => {
    now.value = new Date()
  }, 1000)

})

onUnmounted(() => {
  clearInterval(timer)
})
</script>

<template>
  <header
    class="h-20 shrink-0 flex items-center
           justify-between px-4 sm:px-6
           bg-sg-sidebar border-b border-sg-border"
  >

    <div class="flex items-center gap-4">

      <button
        class="lg:hidden text-sg-muted
               hover:text-sg-text"
        aria-label="Otvori navigaciju"
        @click="$emit('toggle-sidebar')"
      >
        <Menu :size="24" />
      </button>

      <div>

        <p class="text-xs text-sg-muted">
          SenseGuard IoT
        </p>

        <h2 class="text-lg font-semibold">
          {{ pageTitle }}
        </h2>

      </div>

    </div>

    <div class="flex items-center gap-4">

      <!-- System refresh -->
      <button
        class="p-2 rounded-lg text-sg-muted
               hover:bg-sg-card hover:text-sg-primary
               transition-colors"
        title="Osvježi status sustava"
        aria-label="Osvježi status sustava"
        :disabled="system.loading"
        @click="system.checkHealth()"
      >

        <RefreshCw
          :size="19"
          :class="{
            'animate-spin': system.loading
          }"
        />

      </button>

      <!-- Clock -->
      <div
        class="hidden sm:flex items-center gap-3
               pl-4 border-l border-sg-border"
      >

        <Clock
          :size="20"
          class="text-sg-primary"
        />

        <div>

          <p class="text-sm font-medium tabular-nums">
            {{ formattedTime }}
          </p>

          <p class="text-xs text-sg-muted">
            {{ formattedDate }}
          </p>

        </div>

      </div>

    </div>

  </header>
</template>