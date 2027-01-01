<script setup>
import {
  onMounted,
  onUnmounted
} from 'vue'

import { RouterLink } from 'vue-router'

import {
  Cpu,
  Thermometer,
  Activity,
  Zap,
  RefreshCw,
  ArrowRight
} from 'lucide-vue-next'

import {
  subscribeToUpdates,
  wsConnected
} from '@/services/websocket'

import { useMonitoringStore } from '@/stores/monitoring'

const monitoring = useMonitoringStore()

let refreshTimer = null

let unsubscribe = null

let healthRefreshTimer = null

const sensorConfig = {
  temperature: {
    label: 'Temperatura',
    icon: Thermometer,
    color: 'text-orange-400'
  },
  vibration: {
    label: 'Vibracije',
    icon: Activity,
    color: 'text-blue-400'
  },
  power: {
    label: 'Električna snaga',
    icon: Zap,
    color: 'text-sg-warning'
  }
}

function getDeviceSensors(deviceId) {
  return monitoring.sensors.filter(
    sensor => sensor.device_id === deviceId
  )
}

function getReading(deviceId, sensorId) {
  return monitoring.latestReadings[deviceId]?.find(
    reading => reading.sensor_id === sensorId
  )
}

function isFresh(reading) {

  if (!reading) return false

  const age =
    Date.now() -
    new Date(reading.timestamp).getTime()

  return age >= 0 && age <= 15000
}

function getStatus(deviceId) {

  const sensors = getDeviceSensors(deviceId)

  const active = sensors.filter(sensor =>
    isFresh(getReading(deviceId, sensor.id))
  ).length

  if (active === 0) {
    return {
      label: 'Offline',
      color: 'text-sg-danger',
      dot: 'bg-sg-danger'
    }
  }

  if (active < sensors.length) {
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

function formatValue(reading) {

  if (!reading) return '—'

  return Number(reading.value).toFixed(2)
}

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
    <div class="flex items-center justify-between gap-4">

      <div>
        <h1 class="text-2xl font-bold">
          Industrijski uređaji
        </h1>

        <p class="text-sm text-sg-muted mt-1">
          Pregled registriranih uređaja i posljednjih očitanja
        </p>
      </div>

      <button
        class="bg-sg-card border border-sg-border
               rounded-lg p-3 hover:text-sg-primary"
        :disabled="monitoring.loading"
        aria-label="Osvježi uređaje"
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

    <!-- Pogreska -->
    <div
      v-if="monitoring.error"
      class="bg-red-500/10 text-sg-danger
             rounded-lg p-4 text-sm"
    >
      Dohvat podataka nije uspio.
      Prikazani su posljednji dostupni podaci.
      {{ monitoring.error }}
    </div>

    <!-- Uredaji -->
    <div
      class="grid grid-cols-1 md:grid-cols-2
             xl:grid-cols-3 gap-5"
    >

      <article
        v-for="device in monitoring.devices"
        :key="device.id"
        class="bg-sg-card border border-sg-border
               rounded-xl p-5 space-y-5"
      >

        <!-- Zaglavlje kartice -->
        <div class="flex items-center gap-3">

          <div
            class="bg-teal-500/10 text-sg-primary
                   rounded-xl p-3"
          >
            <Cpu :size="26" />
          </div>

          <div class="flex-1">

            <h2 class="font-semibold">
              {{ device.name }}
            </h2>

            <p class="text-xs text-sg-muted">
              {{ device.id }}
            </p>

          </div>

        </div>

        <!-- Status -->
        <div
          class="flex items-center gap-2 text-sm"
          :class="getStatus(device.id).color"
        >

          <span
            class="w-2 h-2 rounded-full"
            :class="getStatus(device.id).dot"
          ></span>

          {{ getStatus(device.id).label }}

        </div>

        <!-- Senzorska ocitanja -->
        <div
          class="border-t border-sg-border
                 pt-4 space-y-3"
        >

          <div
            v-for="sensor in getDeviceSensors(device.id)"
            :key="sensor.id"
            class="flex items-center gap-3
                   bg-sg-background rounded-lg p-3"
          >

            <component
              :is="sensorConfig[sensor.sensor_type]?.icon || Activity"
              :class="sensorConfig[sensor.sensor_type]?.color"
              :size="20"
            />

            <div class="flex-1">

              <p class="text-xs text-sg-muted">
                {{
                  sensorConfig[sensor.sensor_type]?.label
                  || sensor.sensor_type
                }}
              </p>

              <p
                class="text-xs mt-1"
                :class="isFresh(getReading(device.id, sensor.id))
                  ? 'text-sg-success'
                  : 'text-sg-danger'"
              >
                {{
                  isFresh(getReading(device.id, sensor.id))
                    ? 'Aktivan'
                    : 'Nema svježih podataka'
                }}
              </p>

            </div>

            <p class="font-semibold tabular-nums text-sm">

              {{
                formatValue(
                  getReading(device.id, sensor.id)
                )
              }}

              <span class="text-xs text-sg-muted">
                {{ sensor.unit }}
              </span>

            </p>

          </div>

        </div>

        <!-- Poveznica na senzore -->
        <RouterLink
          :to="{
            name: 'sensors',
            query: { device: device.id }
          }"
          class="flex items-center justify-between
                 text-sm text-sg-primary
                 border-t border-sg-border pt-4"
        >
          Pregled senzora
          <ArrowRight :size="17" />
        </RouterLink>

      </article>

    </div>

    <p
      v-if="!monitoring.devices.length"
      class="text-sm text-sg-muted"
    >
      {{
        monitoring.loading
          ? 'Učitavanje uređaja...'
          : 'Nema dostupnih uređaja.'
      }}
    </p>

  </section>
</template>