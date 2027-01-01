<script setup>
import {
  computed,
  onMounted,
  onUnmounted
} from 'vue'

import { RouterLink } from 'vue-router'

import {
  Cpu,
  Activity,
  Bell,
  TriangleAlert,
  RefreshCw,
  ArrowRight
} from 'lucide-vue-next'

import {
  subscribeToUpdates,
  wsConnected
} from '@/services/websocket'

import StatCard from '@/components/StatCard.vue'
import { useMonitoringStore } from '@/stores/monitoring'

const monitoring = useMonitoringStore()

let refreshTimer = null

let unsubscribe = null

let healthRefreshTimer = null

// KPI kartice
const stats = computed(() => [

  {
    title: 'Registrirani uređaji',
    value: monitoring.deviceCount,
    icon: Cpu,
    color: 'text-sg-primary',
    description: 'Industrijski IoT uređaji'
  },

  {
    title: 'Registrirani senzori',
    value: monitoring.sensorCount,
    icon: Activity,
    color: 'text-blue-400',
    description: 'Temperatura, vibracije i snaga'
  },

  {
    title: 'Otvorena upozorenja',
    value: monitoring.activeAlerts,
    icon: Bell,
    color: 'text-sg-warning',
    description: 'Nezatvorena upozorenja'
  },

  {
    title: 'Kritična upozorenja',
    value: monitoring.criticalAlerts,
    icon: TriangleAlert,
    color: 'text-sg-danger',
    description: 'Otvorena kritična upozorenja'
  }

])

// Distribucija anomalija
const anomalyTypes = [
  'threshold',
  'spike',
  'drift',
  'flatline',
  'noise',
  'missing_data',
  'level_shift'
]

const anomalyDistribution = computed(() =>

  anomalyTypes.map(type => ({
    name: type,
    count: monitoring.summary.by_type?.[type] || 0
  }))

)

const maxAnomalyCount = computed(() =>
  Math.max(
    1,
    ...anomalyDistribution.value.map(
      item => item.count
    )
  )
)

// Provjera svjezine senzorskih podataka
function deviceStatus(deviceId) {

  const readings =
    monitoring.latestReadings[deviceId] || []

  const sensors = monitoring.sensors.filter(
    sensor => sensor.device_id === deviceId
  )

  const freshReadings = readings.filter(reading => {

    const age =
      Date.now() -
      new Date(reading.timestamp).getTime()

    return age >= 0 && age <= 15000

  })

  if (freshReadings.length === 0) {

    return {
      label: 'Offline',
      color: 'text-sg-danger',
      dot: 'bg-sg-danger'
    }

  }

  if (freshReadings.length < sensors.length) {

    return {
      label: 'Djelomično aktivan',
      color: 'text-sg-warning',
      dot: 'bg-sg-warning'
    }

  }

  return {
    label: 'Online',
    color: 'text-sg-success',
    dot: 'bg-sg-success'
  }
}

// Formatiranje naziva anomalije
function formatAnomaly(value) {

  return value
    .replaceAll('_', ' ')
    .replace(/\b\w/g, char => char.toUpperCase())

}

// Formatiranje datuma i vremena
function formatDate(value) {

  if (!value) return '—'

  return new Date(value).toLocaleString('hr-HR')

}

// Automatsko osvjezavanje
onMounted(() => {

  monitoring.fetchDashboard()

  unsubscribe = subscribeToUpdates(() => {
    monitoring.fetchDashboard()
  })

  refreshTimer = setInterval(() => {

    if (!wsConnected.value) {
      monitoring.fetchDashboard()
    }

  }, 5000)

  // Rezervno osvjezavanje i tijekom aktivne veze
  // zbog statusa uredaja i Missing Data anomalija

  healthRefreshTimer = setInterval(() => {

    if (wsConnected.value) {
      monitoring.fetchDashboard()
    }

  }, 15000)

})

onUnmounted(() => {

  clearInterval(refreshTimer)
  clearInterval(healthRefreshTimer)

  unsubscribe?.()

})
</script>

<template>
  <section class="space-y-6">

    <!-- Naslov -->
    <div
      class="flex flex-col sm:flex-row
             sm:items-center justify-between gap-4"
    >

      <div>
        <h1 class="text-2xl font-bold">
          Pregled sustava
        </h1>

        <p class="text-sm text-sg-muted mt-1">
          Nadzor industrijskih uređaja i anomalija
        </p>
      </div>

      <div class="flex items-center gap-3">

        <div class="text-right">

          <div
            class="flex items-center gap-2
                   text-xs"
            :class="monitoring.error
              ? 'text-sg-danger'
              : 'text-sg-success'"
          >

            <span
              class="w-2 h-2 rounded-full"
              :class="monitoring.error
                ? 'bg-sg-danger'
                : 'bg-sg-success'"
            ></span>

            {{ monitoring.error
              ? 'Osvježavanje neuspješno'
              : 'Osvježavanje podataka aktivno' }}

          </div>

          <p class="text-xs text-sg-muted mt-1">
            {{ formatDate(monitoring.lastUpdated) }}
          </p>

        </div>

        <button
          class="bg-sg-card border border-sg-border
                 rounded-lg p-3 hover:text-sg-primary"
          :disabled="monitoring.loading"
          aria-label="Osvježi podatke"
          @click="monitoring.fetchDashboard()"
        >

          <RefreshCw
            :size="18"
            :class="{
              'animate-spin': monitoring.loading
            }"
          />

        </button>

      </div>

    </div>

    <!-- Pogreska -->
    <div
      v-if="monitoring.error"
      class="bg-red-500/10 border border-red-500/20
             text-sg-danger rounded-lg p-4 text-sm"
    >
      Dohvat podataka nije uspio.
      Prikazani su posljednji dostupni podaci.
      {{ monitoring.error }}
    </div>

    <!-- Pocetno ucitavanje -->
    <p
      v-if="monitoring.loading && !monitoring.lastUpdated"
      class="text-sg-muted text-sm"
    >
      Učitavanje podataka...
    </p>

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

    <!-- Sredisnji dio -->
    <div class="grid grid-cols-1 xl:grid-cols-2 gap-6">

      <!-- Stanje uredaja -->
      <div
        class="bg-sg-card border border-sg-border
               rounded-xl p-5"
      >

        <div class="flex justify-between items-center mb-5">

          <h2 class="font-semibold">
            Stanje uređaja
          </h2>

          <RouterLink
            to="/devices"
            class="text-xs text-sg-primary
                   flex items-center gap-1"
          >
            Svi uređaji
            <ArrowRight :size="14" />
          </RouterLink>

        </div>

        <div class="space-y-3">

          <div
            v-for="device in monitoring.devices"
            :key="device.id"
            class="flex items-center gap-3
                   bg-sg-background rounded-lg p-3"
          >

            <div
              class="p-2 bg-sg-card rounded-lg
                     text-sg-primary"
            >
              <Cpu :size="20" />
            </div>

            <div class="flex-1 min-w-0">

              <p class="text-sm font-medium">
                {{ device.name }}
              </p>

              <p class="text-xs text-sg-muted">
                {{ device.id }}
              </p>

            </div>

            <div
              class="flex items-center gap-2 text-xs"
              :class="deviceStatus(device.id).color"
            >

              <span
                class="w-2 h-2 rounded-full"
                :class="deviceStatus(device.id).dot"
              ></span>

              {{ deviceStatus(device.id).label }}

            </div>

          </div>

          <p
            v-if="!monitoring.devices.length"
            class="text-sm text-sg-muted"
          >
            Nema dostupnih uređaja.
          </p>

        </div>

      </div>

      <!-- Distribucija anomalija -->
      <div
        class="bg-sg-card border border-sg-border
               rounded-xl p-5"
      >

        <h2 class="font-semibold mb-5">
          Distribucija anomalija
        </h2>

        <div class="space-y-4">

          <div
            v-for="item in anomalyDistribution"
            :key="item.name"
          >

            <div
              class="flex justify-between
                     text-sm mb-1.5"
            >

              <span class="text-sg-muted">
                {{ formatAnomaly(item.name) }}
              </span>

              <span class="font-medium tabular-nums">
                {{ item.count }}
              </span>

            </div>

            <div
              class="h-2 bg-sg-background
                     rounded-full overflow-hidden"
            >

              <div
                class="h-full bg-sg-primary
                       rounded-full transition-all"
                :style="{
                  width:
                    `${item.count / maxAnomalyCount * 100}%`
                }"
              ></div>

            </div>

          </div>

        </div>

      </div>

    </div>

    <!-- Posljednja upozorenja -->
    <div
      class="bg-sg-card border border-sg-border
             rounded-xl p-5"
    >

      <div class="flex items-center justify-between mb-5">

        <h2 class="font-semibold">
          Posljednja upozorenja
        </h2>

        <RouterLink
          to="/alerts"
          class="text-xs text-sg-primary
                 flex items-center gap-1"
        >
          Sva upozorenja
          <ArrowRight :size="14" />
        </RouterLink>

      </div>

      <div class="overflow-x-auto">

        <table class="w-full text-sm text-left">

          <thead class="text-xs text-sg-muted">

            <tr class="border-b border-sg-border">

              <th class="p-3">Uređaj</th>
              <th class="p-3">Senzor</th>
              <th class="p-3">Anomalija</th>
              <th class="p-3">Ozbiljnost</th>
              <th class="p-3">Vrijeme</th>
              <th class="p-3">Status</th>

            </tr>

          </thead>

          <tbody>

            <tr
              v-for="alert in monitoring.alerts"
              :key="alert.id"
              class="border-b border-sg-border
                     hover:bg-sg-background"
            >

              <td class="p-3 font-medium">
                {{ alert.device_name }}
              </td>

              <td class="p-3 text-sg-muted">
                {{ formatAnomaly(alert.sensor_type) }}
              </td>

              <td class="p-3">
                {{ formatAnomaly(alert.anomaly_type) }}
              </td>

              <td class="p-3">

                <span
                  class="px-2 py-1 rounded-md
                         text-xs font-medium"
                  :class="alert.severity === 'critical'
                    ? 'bg-red-500/10 text-sg-danger'
                    : 'bg-amber-500/10 text-sg-warning'"
                >
                  {{ formatAnomaly(alert.severity) }}
                </span>

              </td>

              <td
                class="p-3 text-xs text-sg-muted
                       whitespace-nowrap"
              >
                {{ formatDate(alert.timestamp) }}
              </td>

              <td class="p-3">

                <span
                  class="text-xs"
                  :class="alert.is_resolved
                    ? 'text-sg-success'
                    : 'text-sg-warning'"
                >
                  {{ alert.is_resolved
                    ? 'Zatvoreno'
                    : 'Otvoreno' }}
                </span>

              </td>

            </tr>

            <tr v-if="!monitoring.alerts.length">

              <td
                colspan="6"
                class="p-6 text-center text-sg-muted"
              >
                Nema dostupnih upozorenja.
              </td>

            </tr>

          </tbody>

        </table>

      </div>

    </div>

  </section>
</template>