<script setup>
import {
  ref,
  reactive,
  computed,
  watch,
  onMounted,
  onUnmounted
} from 'vue'

import {
  Bell,
  AlertCircle,
  TriangleAlert,
  CheckCircle,
  RefreshCw,
  FilterX
} from 'lucide-vue-next'

import {
  subscribeToUpdates
} from '@/services/websocket'

import StatCard from '@/components/StatCard.vue'
import AlertTable from '@/components/AlertTable.vue'

import { api } from '@/services/api'

const devices = ref([])
const alerts = ref([])

const summary = ref({
  total: 0,
  active: 0,
  resolved: 0,
  critical: 0,
  warning: 0
})

const loading = ref(false)
const resolvingId = ref(null)
const error = ref(null)
const actionError = ref(null)
const success = ref(null)
const lastUpdated = ref(null)

let refreshTimer = null
let requestId = 0

let unsubscribe = null

const filters = reactive({
  device_id: '',
  anomaly_type: '',
  severity: '',
  is_resolved: ''
})

const anomalyTypes = [
  'threshold',
  'spike',
  'drift',
  'flatline',
  'noise',
  'missing_data',
  'level_shift'
]

const stats = computed(() => [

  {
    title: 'Ukupno upozorenja',
    value: summary.value.total,
    icon: Bell,
    color: 'text-sg-primary',
    description: 'Sva evidentirana upozorenja'
  },

  {
    title: 'Otvorena upozorenja',
    value: summary.value.active,
    icon: AlertCircle,
    color: 'text-sg-warning',
    description: 'Zahtijevaju pregled'
  },

  {
    title: 'Kritična upozorenja',
    value: summary.value.critical,
    icon: TriangleAlert,
    color: 'text-sg-danger',
    description: 'Otvorena kritična upozorenja'
  },

  {
    title: 'Zatvorena upozorenja',
    value: summary.value.resolved,
    icon: CheckCircle,
    color: 'text-sg-success',
    description: 'Pregledana i zatvorena'
  }

])

function formatLabel(value) {
  return value
    .replaceAll('_', ' ')
    .replace(/\b\w/g, char => char.toUpperCase())
}

// Dohvat upozorenja i statistike
async function fetchAlerts() {

  const currentRequest = ++requestId

  loading.value = true
  error.value = null

  try {

    const [alertData, summaryData] =
      await Promise.all([

        api.getAlerts({
          ...filters,
          limit: 100
        }),

        api.getAlertSummary()

      ])

    if (currentRequest !== requestId) return

    alerts.value = alertData
    summary.value = summaryData
    lastUpdated.value = new Date()

  } catch (err) {

    if (currentRequest !== requestId) return

    error.value = err.message

  } finally {

    if (currentRequest === requestId) {
      loading.value = false
    }

  }
}

// Dohvat uredaja za filter
async function fetchDevices() {

  try {
    devices.value = await api.getDevices()
  } catch (err) {
    actionError.value = err.message
  }

}

// Resetiranje filtera
function resetFilters() {

  Object.assign(filters, {
    device_id: '',
    anomaly_type: '',
    severity: '',
    is_resolved: ''
  })

}

// Zatvaranje upozorenja
async function resolveAlert(alertId) {

  if (resolvingId.value !== null) return

  resolvingId.value = alertId
  actionError.value = null
  success.value = null

  try {

    await api.resolveAlert(alertId)

    success.value =
      `Upozorenje #${alertId} uspješno je zatvoreno.`

    await fetchAlerts()

  } catch (err) {

    actionError.value =
      `Zatvaranje upozorenja nije uspjelo: ${err.message}`

  } finally {

    resolvingId.value = null

  }
}

// Osvjezavanje nakon promjene filtera
watch(filters, () => {
  alerts.value = []
  fetchAlerts()
})

// Automatsko osvjezavanje
onMounted(() => {

  fetchDevices()
  fetchAlerts()

  unsubscribe = subscribeToUpdates(() => {

    if (!loading.value && resolvingId.value === null) {
      fetchAlerts()
    }

  })

  refreshTimer = setInterval(() => {

    if (!loading.value && resolvingId.value === null) {
      fetchAlerts()
    }

  }, 5000)

})

onUnmounted(() => {

  clearInterval(refreshTimer)

  unsubscribe?.()

  requestId++

})
</script>

<template>
  <section class="space-y-6">

    <!-- Zaglavlje -->
    <div
      class="flex flex-col sm:flex-row
             sm:items-center justify-between gap-4"
    >

      <div>

        <h1 class="text-2xl font-bold">
          Upozorenja i anomalije
        </h1>

        <p class="text-sm text-sg-muted mt-1">
          Pregled i upravljanje detektiranim anomalijama
        </p>

      </div>

      <div class="flex items-center gap-3">

        <div class="text-xs text-sg-muted">

          Osvježavanje svakih 5 s

          <p class="mt-1">
            {{
              lastUpdated
                ? lastUpdated.toLocaleTimeString('hr-HR')
                : '—'
            }}
          </p>

        </div>

        <button
          class="bg-sg-card border border-sg-border
                 rounded-lg p-3 hover:text-sg-primary"
          :disabled="loading"
          aria-label="Osvježi upozorenja"
          @click="fetchAlerts"
        >

          <RefreshCw
            :size="18"
            :class="{ 'animate-spin': loading }"
          />

        </button>

      </div>

    </div>

    <!-- KPI kartice -->
    <div
      class="grid grid-cols-1 sm:grid-cols-2
             xl:grid-cols-4 gap-4"
    >

      <StatCard
        v-for="stat in stats"
        :key="stat.title"
        v-bind="stat"
      />

    </div>

    <!-- Poruke -->
    <div
      v-if="error || actionError"
      class="bg-red-500/10 border border-red-500/20
             text-sg-danger rounded-lg p-4 text-sm"
    >
      <p v-if="error">
        Dohvat upozorenja nije uspio: {{ error }}
      </p>
      <p v-if="actionError">{{ actionError }}</p>
    </div>

    <div
      v-if="success"
      class="bg-emerald-500/10
             border border-emerald-500/20
             text-sg-success rounded-lg p-4 text-sm
             flex items-center justify-between"
    >

      {{ success }}

      <button
        class="ml-3 text-xs"
        @click="success = null"
      >
        Zatvori
      </button>

    </div>

    <!-- Filteri -->
    <div
      class="bg-sg-card border border-sg-border
             rounded-xl p-5 space-y-4"
    >

      <div class="flex items-center justify-between">

        <h2 class="font-semibold">
          Filtriranje upozorenja
        </h2>

        <button
          class="flex items-center gap-2
                 text-xs text-sg-primary"
          @click="resetFilters"
        >
          <FilterX :size="16" />
          Resetiraj filtere
        </button>

      </div>

      <div
        class="grid grid-cols-1 sm:grid-cols-2
               xl:grid-cols-4 gap-4"
      >

        <div>

          <label
            for="alert-device"
            class="block text-xs text-sg-muted mb-2"
          >
            Uređaj
          </label>

          <select
            id="alert-device"
            v-model="filters.device_id"
            class="w-full bg-sg-background
                   border border-sg-border
                   rounded-lg p-3 text-sm"
          >

            <option value="">Svi uređaji</option>

            <option
              v-for="device in devices"
              :key="device.id"
              :value="device.id"
            >
              {{ device.name }}
            </option>

          </select>

        </div>

        <div>

          <label
            for="alert-type"
            class="block text-xs text-sg-muted mb-2"
          >
            Tip anomalije
          </label>

          <select
            id="alert-type"
            v-model="filters.anomaly_type"
            class="w-full bg-sg-background
                   border border-sg-border
                   rounded-lg p-3 text-sm"
          >

            <option value="">Sve anomalije</option>

            <option
              v-for="type in anomalyTypes"
              :key="type"
              :value="type"
            >
              {{ formatLabel(type) }}
            </option>

          </select>

        </div>

        <div>

          <label
            for="alert-severity"
            class="block text-xs text-sg-muted mb-2"
          >
            Ozbiljnost
          </label>

          <select
            id="alert-severity"
            v-model="filters.severity"
            class="w-full bg-sg-background
                   border border-sg-border
                   rounded-lg p-3 text-sm"
          >

            <option value="">Sve razine</option>
            <option value="warning">Warning</option>
            <option value="critical">Critical</option>

          </select>

        </div>

        <div>

          <label
            for="alert-status"
            class="block text-xs text-sg-muted mb-2"
          >
            Status
          </label>

          <select
            id="alert-status"
            v-model="filters.is_resolved"
            class="w-full bg-sg-background
                   border border-sg-border
                   rounded-lg p-3 text-sm"
          >

            <option value="">Svi statusi</option>
            <option value="false">Otvorena</option>
            <option value="true">Zatvorena</option>

          </select>

        </div>

      </div>

    </div>

    <!-- Broj rezultata -->
    <div class="flex justify-between items-center">

      <p class="text-sm text-sg-muted">
        Prikazano {{ alerts.length }} upozorenja
        (najviše 100)
      </p>

      <p
        v-if="loading"
        class="text-xs text-sg-primary"
      >
        Osvježavanje...
      </p>

    </div>

    <!-- Tablica -->
    <AlertTable
      :alerts="alerts"
      :resolving-id="resolvingId"
      @resolve="resolveAlert"
    />

  </section>
</template>