<script setup>
import { RouterLink } from 'vue-router'

import {
  Activity,
  LayoutDashboard,
  Cpu,
  ChartNoAxesCombined,
  Bell,
  FlaskConical,
  Settings,
  X
} from 'lucide-vue-next'

import { useSystemStore } from '@/stores/system'

const system = useSystemStore()

defineEmits(['close'])

const navigation = [
  {
    name: 'Dashboard',
    path: '/',
    icon: LayoutDashboard
  },
  {
    name: 'Uređaji',
    path: '/devices',
    icon: Cpu
  },
  {
    name: 'Senzori',
    path: '/sensors',
    icon: ChartNoAxesCombined
  },
  {
    name: 'Upozorenja',
    path: '/alerts',
    icon: Bell
  }
]

const management = [
  {
    name: 'Simulacija',
    path: '/simulation',
    icon: FlaskConical
  },
  {
    name: 'Postavke',
    path: '/settings',
    icon: Settings
  }
]
</script>

<template>
  <aside
    class="w-64 h-full flex flex-col
           bg-sg-sidebar border-r border-sg-border"
  >

    <!-- Logo -->
    <div
      class="h-20 flex items-center gap-3 px-5
             border-b border-sg-border"
    >

      <div
        class="p-2.5 rounded-xl
               bg-teal-500/15 text-sg-primary"
      >
        <Activity :size="28" />
      </div>

      <div class="flex-1">
        <h1 class="font-bold text-lg">
          SenseGuard
        </h1>

        <p
          class="text-xs text-sg-muted
                 tracking-wider"
        >
          INDUSTRIAL IoT
        </p>
      </div>

      <button
        class="lg:hidden text-sg-muted"
        aria-label="Zatvori navigaciju"
        @click="$emit('close')"
      >
        <X :size="22" />
      </button>

    </div>

    <!-- Navigation -->
    <nav class="flex-1 px-3 py-6 overflow-y-auto">

      <p
        class="px-3 mb-3 text-xs font-semibold
               tracking-wider text-sg-muted"
      >
        MONITORING
      </p>

      <div class="space-y-1">

        <RouterLink
          v-for="item in navigation"
          :key="item.path"
          :to="item.path"
          exact-active-class="bg-teal-500/15 text-sg-primary"
          class="flex items-center gap-3 px-3 py-3
                 rounded-lg text-sm text-sg-muted
                 hover:bg-sg-card hover:text-sg-text
                 transition-colors"
          @click="$emit('close')"
        >

          <component
            :is="item.icon"
            :size="20"
          />

          {{ item.name }}

        </RouterLink>

      </div>

      <p
        class="px-3 mt-8 mb-3 text-xs
               font-semibold tracking-wider
               text-sg-muted"
      >
        MANAGEMENT
      </p>

      <div class="space-y-1">

        <RouterLink
          v-for="item in management"
          :key="item.path"
          :to="item.path"
          exact-active-class="bg-teal-500/15 text-sg-primary"
          class="flex items-center gap-3 px-3 py-3
                 rounded-lg text-sm text-sg-muted
                 hover:bg-sg-card hover:text-sg-text
                 transition-colors"
          @click="$emit('close')"
        >

          <component
            :is="item.icon"
            :size="20"
          />

          {{ item.name }}

        </RouterLink>

      </div>

    </nav>

    <!-- System status -->
    <div class="p-4 border-t border-sg-border">

      <div
        class="bg-sg-background rounded-lg
               border border-sg-border p-3"
      >

        <div class="flex items-center gap-2">

          <span
            class="w-2.5 h-2.5 rounded-full"
            :class="system.loading
              ? 'bg-sg-warning'
              : system.systemOnline
                ? 'bg-sg-success'
                : 'bg-sg-danger'"
          ></span>

          <span class="text-sm font-medium">

            {{
              system.loading
                ? 'Provjera sustava...'
                : system.systemOnline
                  ? 'Backend online'
                  : 'Backend offline'
            }}

          </span>

        </div>

        <p class="text-xs text-sg-muted mt-2">
          PostgreSQL:
          {{
            system.databaseOnline
              ? 'Connected'
              : 'Unavailable'
          }}
        </p>

      </div>

      <p class="text-xs text-sg-muted mt-4 px-1">
        SenseGuard IoT · v1.0.0
      </p>

    </div>

  </aside>
</template>